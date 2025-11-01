"""GSTN data sync service."""
import json
from typing import Dict, Any, List, Tuple
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.gst import GSTRRecord
from app.modules.gst.gstn_client import get_gstn_client
from app.lib.logger import get_logger

logger = get_logger(__name__)


class GSTNSyncService:
    """Service for syncing GSTR data from GSTN."""

    def __init__(self):
        """Initialize GSTN sync service."""
        self.gstn_client = get_gstn_client()

    async def sync_gstr_2a(
        self, 
        db: Session, 
        organization_id: str,
        gstin: str,
        return_period: str
    ) -> Tuple[int, List[str]]:
        """
        Sync GSTR-2A data from GSTN API.
        
        Args:
            db: Database session
            organization_id: Organization ID
            gstin: GSTIN to fetch data for
            return_period: Return period in MMYYYY format
            
        Returns:
            Tuple of (records_synced, errors)
        """
        try:
            # Fetch data from GSTN
            logger.info("syncing_gstr2a", gstin=gstin, period=return_period)
            gstr_data = await self.gstn_client.fetch_gstr_2a(gstin, return_period)
            
            # Parse and store records
            records_synced, errors = await self._parse_and_store_gstr_data(
                db,
                organization_id,
                gstr_data,
                return_period,
                "2A",
                "gstn_api"
            )
            
            logger.info(
                "gstr2a_sync_completed",
                gstin=gstin,
                period=return_period,
                synced=records_synced,
                errors=len(errors)
            )
            
            return records_synced, errors
            
        except Exception as e:
            logger.error("gstr2a_sync_failed", error=str(e), gstin=gstin, period=return_period)
            raise

    async def sync_gstr_2b(
        self, 
        db: Session, 
        organization_id: str,
        gstin: str,
        return_period: str
    ) -> Tuple[int, List[str]]:
        """
        Sync GSTR-2B data from GSTN API.
        
        Args:
            db: Database session
            organization_id: Organization ID
            gstin: GSTIN to fetch data for
            return_period: Return period in MMYYYY format
            
        Returns:
            Tuple of (records_synced, errors)
        """
        try:
            # Fetch data from GSTN
            logger.info("syncing_gstr2b", gstin=gstin, period=return_period)
            gstr_data = await self.gstn_client.fetch_gstr_2b(gstin, return_period)
            
            # GSTR-2B has different structure
            docdata = gstr_data.get("docdata", {})
            
            # Parse and store records
            records_synced, errors = await self._parse_and_store_gstr_data(
                db,
                organization_id,
                docdata,
                return_period,
                "2B",
                "gstn_api"
            )
            
            logger.info(
                "gstr2b_sync_completed",
                gstin=gstin,
                period=return_period,
                synced=records_synced,
                errors=len(errors)
            )
            
            return records_synced, errors
            
        except Exception as e:
            logger.error("gstr2b_sync_failed", error=str(e), gstin=gstin, period=return_period)
            raise

    async def import_manual_json(
        self,
        db: Session,
        organization_id: str,
        json_data: Dict[str, Any],
        return_period: str,
        return_type: str
    ) -> Tuple[int, List[str]]:
        """
        Import GSTR data from manually uploaded JSON.
        
        Args:
            db: Database session
            organization_id: Organization ID
            json_data: GSTR JSON data
            return_period: Return period in MMYYYY format
            return_type: "2A" or "2B"
            
        Returns:
            Tuple of (records_imported, errors)
        """
        try:
            logger.info("importing_manual_gstr", period=return_period, type=return_type)
            
            # Parse and store records
            records_imported, errors = await self._parse_and_store_gstr_data(
                db,
                organization_id,
                json_data,
                return_period,
                return_type,
                "manual_upload"
            )
            
            logger.info(
                "manual_gstr_import_completed",
                period=return_period,
                imported=records_imported,
                errors=len(errors)
            )
            
            return records_imported, errors
            
        except Exception as e:
            logger.error("manual_gstr_import_failed", error=str(e), period=return_period)
            raise

    async def _parse_and_store_gstr_data(
        self,
        db: Session,
        organization_id: str,
        gstr_data: Dict[str, Any],
        return_period: str,
        return_type: str,
        source: str
    ) -> Tuple[int, List[str]]:
        """
        Parse GSTR data and store in database.
        
        Returns:
            Tuple of (records_stored, errors)
        """
        records_stored = 0
        errors = []
        
        try:
            # Parse B2B invoices (most common)
            b2b_data = gstr_data.get("b2b", [])
            
            for supplier in b2b_data:
                try:
                    seller_gstin = supplier.get("ctin")
                    
                    for invoice_group in supplier.get("inv", []):
                        try:
                            record = self._parse_invoice_record(
                                organization_id,
                                seller_gstin,
                                invoice_group,
                                return_period,
                                return_type,
                                source,
                                gstr_data
                            )
                            
                            # Check if record already exists
                            existing = db.query(GSTRRecord).filter(
                                GSTRRecord.organization_id == organization_id,
                                GSTRRecord.seller_gstin == seller_gstin,
                                GSTRRecord.invoice_no == record['invoice_no'],
                                GSTRRecord.return_period == return_period
                            ).first()
                            
                            if existing:
                                # Update existing record
                                for key, value in record.items():
                                    setattr(existing, key, value)
                            else:
                                # Create new record
                                gstr_record = GSTRRecord(**record)
                                db.add(gstr_record)
                            
                            records_stored += 1
                            
                        except Exception as e:
                            errors.append(f"Invoice parse error: {str(e)}")
                            
                except Exception as e:
                    errors.append(f"Supplier parse error: {str(e)}")
            
            db.commit()
            
        except Exception as e:
            db.rollback()
            errors.append(f"Parse error: {str(e)}")
        
        return records_stored, errors

    def _parse_invoice_record(
        self,
        organization_id: str,
        seller_gstin: str,
        invoice_data: Dict[str, Any],
        return_period: str,
        return_type: str,
        source: str,
        raw_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Parse single invoice record from GSTR data."""
        # Parse invoice details
        invoice_no = invoice_data.get("inum")
        invoice_date_str = invoice_data.get("idt")
        invoice_date = datetime.strptime(invoice_date_str, "%d-%m-%Y") if invoice_date_str else None
        
        invoice_type = invoice_data.get("typ", "B2B")
        
        # Parse invoice value
        invoice_value = Decimal(str(invoice_data.get("val", 0)))
        
        # Parse tax details from items
        items = invoice_data.get("itms", [])
        total_taxable = Decimal("0")
        total_cgst = Decimal("0")
        total_sgst = Decimal("0")
        total_igst = Decimal("0")
        total_cess = Decimal("0")
        
        for item in items:
            item_details = item.get("itm_det", {})
            
            total_taxable += Decimal(str(item_details.get("txval", 0)))
            total_cgst += Decimal(str(item_details.get("camt", 0)))
            total_sgst += Decimal(str(item_details.get("samt", 0)))
            total_igst += Decimal(str(item_details.get("iamt", 0)))
            total_cess += Decimal(str(item_details.get("csamt", 0)))
        
        # Calculate ITC available
        itc_available = total_cgst + total_sgst + total_igst
        
        return {
            'organization_id': organization_id,
            'return_period': return_period,
            'return_type': return_type,
            'seller_gstin': seller_gstin,
            'seller_name': None,  # Not always provided in GSTR data
            'invoice_no': invoice_no,
            'invoice_date': invoice_date,
            'invoice_type': invoice_type,
            'taxable_value': total_taxable,
            'cgst_amount': total_cgst,
            'sgst_amount': total_sgst,
            'igst_amount': total_igst,
            'cess_amount': total_cess,
            'total_value': invoice_value,
            'itc_available': itc_available,
            'reverse_charge': invoice_data.get("rev", "N") == "Y",
            'source': source,
            'raw_data': invoice_data
        }


# Singleton instance
_gstn_sync_service: Any = None


def get_gstn_sync_service() -> GSTNSyncService:
    """Get GSTN sync service singleton instance."""
    global _gstn_sync_service
    if _gstn_sync_service is None:
        _gstn_sync_service = GSTNSyncService()
    return _gstn_sync_service

