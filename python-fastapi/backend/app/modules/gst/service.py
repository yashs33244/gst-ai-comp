"""Business logic service for GST compliance."""
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple
from decimal import Decimal

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, select
from fastapi import UploadFile

from app.models.gst import (
    Organization, Invoice, InvoiceStatus, 
    GSTRRecord, ReconciliationResult, GSTR3BReport, Deadline
)
from app.modules.gst.schemas import (
    InvoiceCreate, InvoiceUpdate, InvoiceFilters,
    OrganizationCreate, BulkInvoiceRow
)
from app.modules.gst.parsers.invoice_parser import get_invoice_parser
from app.modules.gst.bulk_import import get_bulk_import_service
from app.config import settings
from app.lib.logger import get_logger

logger = get_logger(__name__)


class GSTService:
    """Main service for GST compliance operations."""

    def __init__(self):
        """Initialize GST service."""
        self.upload_dir = Path(settings.upload_storage_path)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.invoice_parser = get_invoice_parser()
        self.bulk_import_service = get_bulk_import_service()

    # Organization methods
    async def create_organization(
        self, 
        db: Session, 
        user_id: str, 
        org_data: OrganizationCreate
    ) -> Organization:
        """Create new organization."""
        try:
            org = Organization(
                user_id=user_id,
                **org_data.model_dump()
            )
            db.add(org)
            await db.flush()  # Flush to get database-generated values
            await db.commit()
            await db.refresh(org)
            
            # Verify all required fields are present
            if not org.id or org.is_active is None or not org.created_at:
                logger.error("organization_missing_fields", 
                           id=org.id, is_active=org.is_active, created_at=org.created_at)
                raise ValueError("Organization missing required fields")
            
            logger.info("organization_created", org_id=org.id, gstin=org.gstin)
            return org
            
        except Exception as e:
            await db.rollback()
            logger.error("organization_creation_failed", error=str(e))
            raise

    async def get_user_organizations(
        self, 
        db: Session, 
        user_id: str
    ) -> List[Organization]:
        """Get all organizations for a user."""
        result = await db.execute(
            select(Organization).where(Organization.user_id == user_id)
        )
        return result.scalars().all()

    async def get_organization(
        self, 
        db: Session, 
        org_id: str,
        user_id: Optional[str] = None
    ) -> Optional[Organization]:
        """Get organization by ID."""
        stmt = select(Organization).where(Organization.id == org_id)
        if user_id:
            stmt = stmt.where(Organization.user_id == user_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    # Invoice methods
    async def upload_invoice(
        self, 
        db: Session, 
        organization_id: str,
        file: UploadFile
    ) -> Tuple[bool, Optional[Invoice], Optional[str], dict]:
        """
        Upload and process invoice file.
        
        Returns:
            Tuple of (success, invoice, error_message, extracted_data)
        """
        try:
            # Validate file type
            file_ext = Path(file.filename).suffix.lower()
            if file_ext.replace('.', '') not in settings.allowed_image_types:
                return False, None, f"Invalid file type: {file_ext}", {}
            
            # Check file size
            file_bytes = await file.read()
            file_size_mb = len(file_bytes) / (1024 * 1024)
            if file_size_mb > settings.max_upload_size_mb:
                return False, None, f"File size {file_size_mb:.2f}MB exceeds limit of {settings.max_upload_size_mb}MB", {}
            
            # Save file
            file_path = self._save_upload_file(file.filename, file_bytes, organization_id)
            
            # Parse invoice using OCR
            parse_result = await self.invoice_parser.parse_from_bytes(file_bytes, file_ext)
            
            if not parse_result['success']:
                return False, None, parse_result.get('error', 'OCR processing failed'), {}
            
            extracted_data = parse_result['extracted_data']
            
            # Create invoice record
            invoice_create = self._build_invoice_from_extracted(
                organization_id,
                extracted_data,
                file_path,
                parse_result['raw_text'],
                parse_result['final_confidence']
            )
            
            invoice = Invoice(**invoice_create)
            invoice.status = InvoiceStatus.REVIEW_REQUIRED if parse_result['requires_review'] else InvoiceStatus.COMPLETED
            
            db.add(invoice)
            db.commit()
            db.refresh(invoice)
            
            logger.info(
                "invoice_uploaded",
                invoice_id=invoice.id,
                confidence=parse_result['final_confidence'],
                requires_review=parse_result['requires_review']
            )
            
            return True, invoice, None, parse_result
            
        except Exception as e:
            db.rollback()
            logger.error("invoice_upload_failed", error=str(e))
            return False, None, str(e), {}

    async def bulk_import_invoices(
        self,
        db: Session,
        organization_id: str,
        file: UploadFile
    ) -> Tuple[int, int, List[str], List[str]]:
        """
        Bulk import invoices from CSV/XLSX.
        
        Returns:
            Tuple of (successful_count, failed_count, invoice_ids, errors)
        """
        try:
            file_ext = Path(file.filename).suffix.lower().replace('.', '')
            file_bytes = await file.read()
            
            # Parse file
            success, rows, errors = await self.bulk_import_service.parse_file(file_bytes, file_ext)
            
            if not success:
                return 0, 0, [], errors
            
            # Import rows
            invoice_ids = []
            import_errors = []
            
            for idx, row_data in enumerate(rows):
                try:
                    # Add organization_id
                    row_data['organization_id'] = organization_id
                    row_data['source_type'] = 'csv'
                    row_data['status'] = InvoiceStatus.COMPLETED
                    
                    invoice = Invoice(**row_data)
                    db.add(invoice)
                    db.flush()
                    
                    invoice_ids.append(invoice.id)
                    
                except Exception as e:
                    import_errors.append(f"Row {idx + 2}: {str(e)}")
                    db.rollback()
            
            db.commit()
            
            successful = len(invoice_ids)
            failed = len(import_errors)
            
            logger.info(
                "bulk_import_completed",
                successful=successful,
                failed=failed,
                organization_id=organization_id
            )
            
            return successful, failed, invoice_ids, import_errors + errors
            
        except Exception as e:
            db.rollback()
            logger.error("bulk_import_failed", error=str(e))
            raise

    async def get_invoices(
        self,
        db: Session,
        organization_id: str,
        filters: InvoiceFilters
    ) -> Tuple[List[Invoice], int]:
        """Get invoices with filters and pagination."""
        query = db.query(Invoice).filter(Invoice.organization_id == organization_id)
        
        # Apply filters
        if filters.status:
            query = query.filter(Invoice.status == filters.status)
        
        if filters.seller_gstin:
            query = query.filter(Invoice.seller_gstin == filters.seller_gstin)
        
        if filters.date_from:
            query = query.filter(Invoice.invoice_date >= filters.date_from)
        
        if filters.date_to:
            query = query.filter(Invoice.invoice_date <= filters.date_to)
        
        if filters.is_reconciled is not None:
            query = query.filter(Invoice.is_reconciled == filters.is_reconciled)
        
        if filters.min_amount:
            query = query.filter(Invoice.total_value >= filters.min_amount)
        
        if filters.max_amount:
            query = query.filter(Invoice.total_value <= filters.max_amount)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        invoices = query.order_by(desc(Invoice.created_at)).offset(offset).limit(filters.page_size).all()
        
        return invoices, total

    async def get_invoice(
        self,
        db: Session,
        invoice_id: str,
        organization_id: Optional[str] = None
    ) -> Optional[Invoice]:
        """Get single invoice by ID."""
        query = db.query(Invoice).filter(Invoice.id == invoice_id)
        if organization_id:
            query = query.filter(Invoice.organization_id == organization_id)
        return query.first()

    async def update_invoice(
        self,
        db: Session,
        invoice_id: str,
        invoice_update: InvoiceUpdate,
        organization_id: Optional[str] = None
    ) -> Optional[Invoice]:
        """Update invoice."""
        try:
            invoice = await self.get_invoice(db, invoice_id, organization_id)
            if not invoice:
                return None
            
            # Update fields
            update_data = invoice_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(invoice, field, value)
            
            db.commit()
            db.refresh(invoice)
            
            logger.info("invoice_updated", invoice_id=invoice_id)
            return invoice
            
        except Exception as e:
            db.rollback()
            logger.error("invoice_update_failed", error=str(e), invoice_id=invoice_id)
            raise

    async def delete_invoice(
        self,
        db: Session,
        invoice_id: str,
        organization_id: Optional[str] = None
    ) -> bool:
        """Delete invoice."""
        try:
            invoice = await self.get_invoice(db, invoice_id, organization_id)
            if not invoice:
                return False
            
            # Delete file if exists
            if invoice.file_path and os.path.exists(invoice.file_path):
                os.remove(invoice.file_path)
            
            db.delete(invoice)
            db.commit()
            
            logger.info("invoice_deleted", invoice_id=invoice_id)
            return True
            
        except Exception as e:
            db.rollback()
            logger.error("invoice_deletion_failed", error=str(e), invoice_id=invoice_id)
            raise

    # Helper methods
    def _save_upload_file(
        self, 
        filename: str, 
        file_bytes: bytes, 
        organization_id: str
    ) -> str:
        """Save uploaded file to disk."""
        # Create organization upload directory
        org_upload_dir = self.upload_dir / organization_id
        org_upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_ext = Path(filename).suffix
        unique_filename = f"{timestamp}_{filename}"
        file_path = org_upload_dir / unique_filename
        
        # Write file
        with open(file_path, 'wb') as f:
            f.write(file_bytes)
        
        return str(file_path)

    def _build_invoice_from_extracted(
        self,
        organization_id: str,
        extracted_data: dict,
        file_path: str,
        raw_text: str,
        confidence: float
    ) -> dict:
        """Build invoice creation dict from extracted data."""
        # Parse date
        invoice_date = extracted_data.get('invoice_date')
        if invoice_date:
            if isinstance(invoice_date, str):
                invoice_date = datetime.fromisoformat(invoice_date)
        else:
            invoice_date = datetime.now()
        
        return {
            'organization_id': organization_id,
            'seller_gstin': extracted_data.get('seller_gstin', 'UNKNOWN000000000'),
            'seller_name': extracted_data.get('seller_name'),
            'invoice_no': extracted_data.get('invoice_no', 'UNKNOWN'),
            'invoice_date': invoice_date,
            'hsn_code': extracted_data.get('hsn_code'),
            'taxable_value': Decimal(str(extracted_data.get('taxable_value', 0))),
            'cgst_rate': Decimal(str(extracted_data['cgst_rate'])) if extracted_data.get('cgst_rate') else None,
            'cgst_amount': Decimal(str(extracted_data['cgst_amount'])) if extracted_data.get('cgst_amount') else None,
            'sgst_rate': Decimal(str(extracted_data['sgst_rate'])) if extracted_data.get('sgst_rate') else None,
            'sgst_amount': Decimal(str(extracted_data['sgst_amount'])) if extracted_data.get('sgst_amount') else None,
            'igst_rate': Decimal(str(extracted_data['igst_rate'])) if extracted_data.get('igst_rate') else None,
            'igst_amount': Decimal(str(extracted_data['igst_amount'])) if extracted_data.get('igst_amount') else None,
            'total_value': Decimal(str(extracted_data.get('total_value', 0))),
            'source_type': 'upload',
            'file_path': file_path,
            'raw_ocr_text': raw_text,
            'extracted_data': extracted_data,
            'ocr_confidence': Decimal(str(confidence))
        }


# Singleton instance
_gst_service: Optional[GSTService] = None


def get_gst_service() -> GSTService:
    """Get GST service singleton instance."""
    global _gst_service
    if _gst_service is None:
        _gst_service = GSTService()
    return _gst_service

