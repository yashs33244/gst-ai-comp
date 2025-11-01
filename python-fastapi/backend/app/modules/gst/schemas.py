"""Pydantic schemas for GST module."""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator
from enum import Enum

from app.models.gst import MatchStatus, MismatchType, InvoiceStatus, DeadlineStatus


# Organization schemas
class OrganizationCreate(BaseModel):
    """Schema for creating organization."""
    gstin: str = Field(..., min_length=15, max_length=15)
    business_name: str
    trade_name: Optional[str] = None
    state_code: str = Field(..., min_length=2, max_length=2)
    address: Optional[str] = None
    industry_type: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    registration_date: Optional[datetime] = None


class OrganizationResponse(BaseModel):
    """Schema for organization response."""
    id: str
    user_id: str
    gstin: str
    business_name: str
    trade_name: Optional[str] = None
    state_code: str
    address: Optional[str] = None
    industry_type: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    registration_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# Invoice schemas
class InvoiceCreate(BaseModel):
    """Schema for creating invoice."""
    organization_id: str
    seller_gstin: str = Field(..., min_length=15, max_length=15)
    seller_name: Optional[str] = None
    invoice_no: str
    invoice_date: datetime
    hsn_code: Optional[str] = None
    item_description: Optional[str] = None
    taxable_value: Decimal
    cgst_rate: Optional[Decimal] = None
    cgst_amount: Optional[Decimal] = None
    sgst_rate: Optional[Decimal] = None
    sgst_amount: Optional[Decimal] = None
    igst_rate: Optional[Decimal] = None
    igst_amount: Optional[Decimal] = None
    cess_amount: Optional[Decimal] = Field(default=Decimal("0"))
    total_value: Decimal
    itc_eligible: bool = True
    reverse_charge: bool = False
    notes: Optional[str] = None


class InvoiceUpdate(BaseModel):
    """Schema for updating invoice."""
    seller_gstin: Optional[str] = Field(None, min_length=15, max_length=15)
    seller_name: Optional[str] = None
    invoice_no: Optional[str] = None
    invoice_date: Optional[datetime] = None
    hsn_code: Optional[str] = None
    item_description: Optional[str] = None
    taxable_value: Optional[Decimal] = None
    cgst_rate: Optional[Decimal] = None
    cgst_amount: Optional[Decimal] = None
    sgst_rate: Optional[Decimal] = None
    sgst_amount: Optional[Decimal] = None
    igst_rate: Optional[Decimal] = None
    igst_amount: Optional[Decimal] = None
    cess_amount: Optional[Decimal] = None
    total_value: Optional[Decimal] = None
    itc_eligible: Optional[bool] = None
    reverse_charge: Optional[bool] = None
    notes: Optional[str] = None
    status: Optional[InvoiceStatus] = None


class InvoiceResponse(BaseModel):
    """Schema for invoice response."""
    id: str
    organization_id: str
    seller_gstin: str
    seller_name: Optional[str] = None
    invoice_no: str
    invoice_date: datetime
    hsn_code: Optional[str] = None
    item_description: Optional[str] = None
    taxable_value: Decimal
    cgst_rate: Optional[Decimal] = None
    cgst_amount: Optional[Decimal] = None
    sgst_rate: Optional[Decimal] = None
    sgst_amount: Optional[Decimal] = None
    igst_rate: Optional[Decimal] = None
    igst_amount: Optional[Decimal] = None
    cess_amount: Decimal
    total_value: Decimal
    itc_eligible: bool
    itc_claimed: Optional[Decimal] = None
    reverse_charge: bool
    ocr_confidence: Optional[Decimal] = None
    source_type: str
    file_path: Optional[str] = None
    status: InvoiceStatus
    is_reconciled: bool
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# Upload response
class UploadResponse(BaseModel):
    """Response for invoice upload."""
    success: bool
    invoice_id: Optional[str] = None
    message: str
    extracted_data: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    requires_review: bool = False
    errors: Optional[List[str]] = None


# Bulk import schemas
class BulkInvoiceRow(BaseModel):
    """Schema for bulk import row."""
    seller_gstin: str
    invoice_no: str
    invoice_date: str  # Will be parsed
    hsn_code: Optional[str] = None
    taxable_value: Decimal
    cgst_rate: Optional[Decimal] = None
    cgst_amount: Optional[Decimal] = None
    sgst_rate: Optional[Decimal] = None
    sgst_amount: Optional[Decimal] = None
    igst_rate: Optional[Decimal] = None
    igst_amount: Optional[Decimal] = None
    total_value: Decimal
    itc_eligible: Optional[bool] = True
    reverse_charge: Optional[bool] = False


class BulkImportResponse(BaseModel):
    """Response for bulk import."""
    success: bool
    total_rows: int
    successful: int
    failed: int
    invoice_ids: List[str]
    errors: List[Dict[str, Any]]


# Reconciliation schemas
class ReconciliationRunRequest(BaseModel):
    """Request to run reconciliation."""
    organization_id: str
    return_period: str = Field(..., pattern=r'^\d{6}$')  # MMYYYY format


class ReconciliationResultResponse(BaseModel):
    """Response for reconciliation result."""
    id: str
    organization_id: str
    invoice_id: Optional[str] = None
    gstr_record_id: Optional[str] = None
    reconciliation_date: datetime
    return_period: str
    match_status: MatchStatus
    mismatch_type: Optional[MismatchType] = None
    amount_difference: Optional[Decimal] = None
    date_difference_days: Optional[int] = None
    is_resolved: bool
    risk_score: int
    itc_at_risk: Optional[Decimal] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReconciliationSummary(BaseModel):
    """Summary of reconciliation results."""
    total_invoices: int
    matched_count: int
    unmatched_invoice_count: int
    unmatched_gstr_count: int
    partial_match_count: int
    total_itc_available: Decimal
    total_itc_at_risk: Decimal
    match_rate: float


# GSTR-3B schemas
class GSTR3BGenerateRequest(BaseModel):
    """Request to generate GSTR-3B."""
    organization_id: str
    return_period: str = Field(..., pattern=r'^\d{6}$')
    financial_year: str = Field(..., pattern=r'^\d{4}-\d{2}$')


class GSTR3BReportResponse(BaseModel):
    """Response for GSTR-3B report."""
    id: str
    organization_id: str
    return_period: str
    financial_year: str
    itc_total: Decimal
    itc_net: Decimal
    total_tax_liability: Decimal
    is_filed: bool
    filing_date: Optional[datetime] = None
    json_export_path: Optional[str] = None
    excel_export_path: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# Deadline schemas
class DeadlineResponse(BaseModel):
    """Response for deadline."""
    id: str
    organization_id: str
    return_type: str
    return_period: str
    due_date: datetime
    status: DeadlineStatus
    is_filed: bool
    filed_date: Optional[datetime] = None
    risk_score: int
    itc_at_risk: Optional[Decimal] = None
    penalty_estimated: Optional[Decimal] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# Dashboard schemas
class DashboardSummary(BaseModel):
    """Dashboard summary statistics."""
    total_itc_available: Decimal
    potential_itc_lost: Decimal
    total_invoices: int
    reconciled_invoices: int
    unreconciled_invoices: int
    match_rate: float
    upcoming_deadlines_count: int
    overdue_deadlines_count: int
    top_mismatches: List[Dict[str, Any]]


class ChartData(BaseModel):
    """Chart data for dashboard."""
    itc_trend: List[Dict[str, Any]]
    reconciliation_rate_trend: List[Dict[str, Any]]
    tax_liability_by_rate: List[Dict[str, Any]]
    top_suppliers: List[Dict[str, Any]]


# Filter and pagination
class InvoiceFilters(BaseModel):
    """Filters for invoice list."""
    status: Optional[InvoiceStatus] = None
    seller_gstin: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    is_reconciled: Optional[bool] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PaginatedResponse(BaseModel):
    """Generic paginated response."""
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int

