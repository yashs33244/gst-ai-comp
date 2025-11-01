"""API routes for GST compliance."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status, Query
from sqlalchemy.orm import Session

from app.lib.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.modules.gst.service import get_gst_service
from app.modules.gst.schemas import (
    OrganizationCreate, OrganizationResponse,
    InvoiceResponse, InvoiceUpdate, InvoiceFilters,
    UploadResponse, BulkImportResponse, PaginatedResponse,
    ReconciliationRunRequest, ReconciliationSummary,
    GSTR3BGenerateRequest, GSTR3BReportResponse,
    DashboardSummary
)
from app.modules.gst.gstn_sync import get_gstn_sync_service
from app.modules.gst.reconciliation_engine import get_reconciliation_engine
from app.modules.gst.gstr3b_service import get_gstr3b_service
from app.modules.gst.analytics_service import get_analytics_service
from app.lib.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["GST Compliance"])
gst_service = get_gst_service()
gstn_sync = get_gstn_sync_service()
reconciliation_engine = get_reconciliation_engine()
gstr3b_service = get_gstr3b_service()
analytics_service = get_analytics_service()


# Organization endpoints
@router.post("/gst/organizations", response_model=OrganizationResponse)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new organization."""
    try:
        organization = await gst_service.create_organization(db, current_user.id, org_data)
        return organization
    except Exception as e:
        logger.error("create_organization_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gst/organizations", response_model=List[OrganizationResponse])
async def get_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all organizations for current user."""
    organizations = await gst_service.get_user_organizations(db, current_user.id)
    return organizations


@router.get("/gst/organizations/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get organization by ID."""
    organization = await gst_service.get_organization(db, org_id, current_user.id)
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization


# Invoice endpoints
@router.post("/gst/invoices/upload", response_model=UploadResponse)
async def upload_invoice(
    organization_id: str = Query(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and process invoice image/PDF."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Upload and process invoice
        success, invoice, error, parse_result = await gst_service.upload_invoice(
            db, 
            organization_id, 
            file
        )
        
        if not success:
            return UploadResponse(
                success=False,
                message=error or "Failed to process invoice",
                requires_review=True,
                errors=[error] if error else []
            )
        
        return UploadResponse(
            success=True,
            invoice_id=invoice.id,
            message="Invoice uploaded successfully",
            extracted_data=parse_result.get('extracted_data', {}),
            confidence=parse_result.get('final_confidence'),
            requires_review=parse_result.get('requires_review', False)
        )
        
    except Exception as e:
        logger.error("upload_invoice_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/gst/invoices/bulk-import", response_model=BulkImportResponse)
async def bulk_import_invoices(
    organization_id: str = Query(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Bulk import invoices from CSV/XLSX."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Import invoices
        successful, failed, invoice_ids, errors = await gst_service.bulk_import_invoices(
            db,
            organization_id,
            file
        )
        
        return BulkImportResponse(
            success=failed == 0,
            total_rows=successful + failed,
            successful=successful,
            failed=failed,
            invoice_ids=invoice_ids,
            errors=[{"error": err} for err in errors]
        )
        
    except Exception as e:
        logger.error("bulk_import_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gst/invoices", response_model=PaginatedResponse)
async def get_invoices(
    organization_id: str = Query(...),
    status: str = Query(None),
    seller_gstin: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    is_reconciled: bool = Query(None),
    min_amount: float = Query(None),
    max_amount: float = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get invoices with filters and pagination."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Build filters
        filters = InvoiceFilters(
            status=status,
            seller_gstin=seller_gstin,
            date_from=date_from,
            date_to=date_to,
            is_reconciled=is_reconciled,
            min_amount=min_amount,
            max_amount=max_amount,
            page=page,
            page_size=page_size
        )
        
        # Get invoices
        invoices, total = await gst_service.get_invoices(db, organization_id, filters)
        
        total_pages = (total + page_size - 1) // page_size
        
        return PaginatedResponse(
            items=[InvoiceResponse.model_validate(inv) for inv in invoices],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error("get_invoices_failed", error=str(e), user_id=current_user.id)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gst/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: str,
    organization_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get invoice by ID."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        invoice = await gst_service.get_invoice(db, invoice_id, organization_id)
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        return invoice
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_invoice_failed", error=str(e), invoice_id=invoice_id)
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/gst/invoices/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: str,
    invoice_update: InvoiceUpdate,
    organization_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update invoice."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        invoice = await gst_service.update_invoice(db, invoice_id, invoice_update, organization_id)
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        return invoice
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("update_invoice_failed", error=str(e), invoice_id=invoice_id)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/gst/invoices/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_invoice(
    invoice_id: str,
    organization_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete invoice."""
    try:
        # Verify organization belongs to user
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        success = await gst_service.delete_invoice(db, invoice_id, organization_id)
        if not success:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("delete_invoice_failed", error=str(e), invoice_id=invoice_id)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gst/invoices/template/csv")
async def download_csv_template(
    current_user: User = Depends(get_current_user)
):
    """Download CSV template for bulk import."""
    from fastapi.responses import Response
    
    csv_content = gst_service.bulk_import_service.generate_template_csv()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=invoice_template.csv"}
    )


# Reconciliation endpoints
@router.post("/gst/reconciliation/run")
async def run_reconciliation(
    request: ReconciliationRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run reconciliation for a return period."""
    try:
        org = await gst_service.get_organization(db, request.organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        count, summary = await reconciliation_engine.run_reconciliation(
            db,
            request.organization_id,
            request.return_period
        )
        
        return {
            "success": True,
            "records_processed": count,
            "summary": summary
        }
    except Exception as e:
        logger.error("run_reconciliation_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/gst/reconciliation/summary")
async def get_reconciliation_summary(
    organization_id: str = Query(...),
    return_period: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get reconciliation summary for a period."""
    try:
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Get summary from reconciliation results
        results = db.query(ReconciliationResult).filter(
            ReconciliationResult.organization_id == organization_id,
            ReconciliationResult.return_period == return_period
        ).all()
        
        # Calculate summary
        from app.models.gst import MatchStatus
        total = len(results)
        matched = sum(1 for r in results if r.match_status == MatchStatus.MATCHED)
        unmatched_inv = sum(1 for r in results if r.match_status == MatchStatus.UNMATCHED_INVOICE)
        unmatched_gstr = sum(1 for r in results if r.match_status == MatchStatus.UNMATCHED_GSTR)
        partial = sum(1 for r in results if r.match_status == MatchStatus.PARTIAL)
        
        return ReconciliationSummary(
            total_invoices=total,
            matched_count=matched,
            unmatched_invoice_count=unmatched_inv,
            unmatched_gstr_count=unmatched_gstr,
            partial_match_count=partial,
            total_itc_available=sum(r.itc_at_risk or 0 for r in results if r.match_status == MatchStatus.MATCHED),
            total_itc_at_risk=sum(r.itc_at_risk or 0 for r in results if r.match_status != MatchStatus.MATCHED),
            match_rate=(matched / total * 100) if total > 0 else 0
        )
    except Exception as e:
        logger.error("get_reconciliation_summary_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# GSTR-3B endpoints
@router.post("/gst/gstr3b/generate", response_model=GSTR3BReportResponse)
async def generate_gstr3b(
    request: GSTR3BGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate GSTR-3B report."""
    try:
        org = await gst_service.get_organization(db, request.organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        report = await gstr3b_service.generate_report(
            db,
            request.organization_id,
            request.return_period,
            request.financial_year
        )
        
        return report
    except Exception as e:
        logger.error("generate_gstr3b_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# Dashboard analytics
@router.get("/gst/dashboard/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    organization_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard summary statistics."""
    try:
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        summary = await analytics_service.get_dashboard_summary(db, organization_id)
        return summary
    except Exception as e:
        logger.error("get_dashboard_summary_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# GSTN Sync endpoints
@router.post("/gst/gstn/sync-2a")
async def sync_gstr2a(
    organization_id: str = Query(...),
    return_period: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sync GSTR-2A data from GSTN."""
    try:
        org = await gst_service.get_organization(db, organization_id, current_user.id)
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        synced, errors = await gstn_sync.sync_gstr_2a(
            db,
            organization_id,
            org.gstin,
            return_period
        )
        
        return {
            "success": len(errors) == 0,
            "records_synced": synced,
            "errors": errors
        }
    except Exception as e:
        logger.error("sync_gstr2a_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

