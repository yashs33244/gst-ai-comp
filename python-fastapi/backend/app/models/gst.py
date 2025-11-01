"""GST Compliance database models."""
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    String,
    Integer,
    Text,
    JSON,
    ForeignKey,
    Numeric,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.lib.database import Base
import uuid
import enum


def generate_uuid():
    """Generate UUID string."""
    return str(uuid.uuid4())


class MatchStatus(str, enum.Enum):
    """Reconciliation match status."""

    MATCHED = "matched"
    PARTIAL = "partial"
    UNMATCHED_INVOICE = "unmatched_invoice"
    UNMATCHED_GSTR = "unmatched_gstr"


class MismatchType(str, enum.Enum):
    """Types of mismatches."""

    MISSING_SELLER_FILING = "missing_seller_filing"
    INCORRECT_GSTIN = "incorrect_gstin"
    AMOUNT_MISMATCH = "amount_mismatch"
    TAX_RATE_MISMATCH = "tax_rate_mismatch"
    DATE_MISMATCH = "date_mismatch"
    DUPLICATE_ENTRY = "duplicate_entry"


class InvoiceStatus(str, enum.Enum):
    """Invoice processing status."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REVIEW_REQUIRED = "review_required"


class DeadlineStatus(str, enum.Enum):
    """Filing deadline status."""

    UPCOMING = "upcoming"
    DUE_SOON = "due_soon"
    OVERDUE = "overdue"
    FILED = "filed"


class Organization(Base):
    """Organization/Business entity model."""

    __tablename__ = "organizations"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    gstin = Column(String(15), unique=True, nullable=False, index=True)
    business_name = Column(String(255), nullable=False)
    trade_name = Column(String(255), nullable=True)
    state_code = Column(String(2), nullable=False)
    address = Column(Text, nullable=True)
    industry_type = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True, server_default='true')
    registration_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="organizations")
    invoices = relationship("Invoice", back_populates="organization", cascade="all, delete-orphan")
    gstr_records = relationship("GSTRRecord", back_populates="organization", cascade="all, delete-orphan")
    reconciliation_results = relationship(
        "ReconciliationResult", back_populates="organization", cascade="all, delete-orphan"
    )
    gstr3b_reports = relationship("GSTR3BReport", back_populates="organization", cascade="all, delete-orphan")
    deadlines = relationship("Deadline", back_populates="organization", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_org_user_gstin", "user_id", "gstin"),)


class Invoice(Base):
    """Purchase invoice model with OCR data."""

    __tablename__ = "gst_invoices"

    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    
    # Invoice details
    seller_gstin = Column(String(15), nullable=False, index=True)
    seller_name = Column(String(255), nullable=True)
    invoice_no = Column(String(100), nullable=False, index=True)
    invoice_date = Column(DateTime, nullable=False, index=True)
    
    # HSN and item details
    hsn_code = Column(String(8), nullable=True)
    item_description = Column(Text, nullable=True)
    
    # Financial values
    taxable_value = Column(Numeric(15, 2), nullable=False)
    cgst_rate = Column(Numeric(5, 2), nullable=True)
    cgst_amount = Column(Numeric(15, 2), nullable=True)
    sgst_rate = Column(Numeric(5, 2), nullable=True)
    sgst_amount = Column(Numeric(15, 2), nullable=True)
    igst_rate = Column(Numeric(5, 2), nullable=True)
    igst_amount = Column(Numeric(15, 2), nullable=True)
    cess_amount = Column(Numeric(15, 2), default=0)
    total_value = Column(Numeric(15, 2), nullable=False)
    
    # ITC details
    itc_eligible = Column(Boolean, default=True)
    itc_claimed = Column(Numeric(15, 2), nullable=True)
    reverse_charge = Column(Boolean, default=False)
    
    # OCR metadata
    ocr_confidence = Column(Numeric(5, 2), nullable=True)
    source_type = Column(String(20), nullable=False)  # upload, whatsapp, csv, manual
    file_path = Column(Text, nullable=True)
    raw_ocr_text = Column(Text, nullable=True)
    extracted_data = Column(JSON, nullable=True)
    
    # Processing status
    status = Column(SQLEnum(InvoiceStatus), default=InvoiceStatus.PENDING, nullable=False)
    is_reconciled = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="invoices")
    reconciliation_results = relationship(
        "ReconciliationResult", back_populates="invoice", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_invoice_org_date", "organization_id", "invoice_date"),
        Index("idx_invoice_seller_no", "seller_gstin", "invoice_no"),
        Index("idx_invoice_status", "status"),
    )


class GSTRRecord(Base):
    """GSTR-2A/2B records from GSTN."""

    __tablename__ = "gstr_records"

    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    
    # GSTR details
    return_period = Column(String(7), nullable=False)  # MMYYYY format
    return_type = Column(String(10), nullable=False)  # 2A or 2B
    filing_date = Column(DateTime, nullable=True)
    
    # Supplier details
    seller_gstin = Column(String(15), nullable=False, index=True)
    seller_name = Column(String(255), nullable=True)
    
    # Invoice details
    invoice_no = Column(String(100), nullable=False, index=True)
    invoice_date = Column(DateTime, nullable=False, index=True)
    invoice_type = Column(String(50), nullable=True)  # B2B, B2BA, etc.
    
    # Financial values
    taxable_value = Column(Numeric(15, 2), nullable=False)
    cgst_amount = Column(Numeric(15, 2), nullable=True)
    sgst_amount = Column(Numeric(15, 2), nullable=True)
    igst_amount = Column(Numeric(15, 2), nullable=True)
    cess_amount = Column(Numeric(15, 2), default=0)
    total_value = Column(Numeric(15, 2), nullable=False)
    
    # ITC details
    itc_available = Column(Numeric(15, 2), nullable=True)
    itc_unavailable_reason = Column(String(100), nullable=True)
    reverse_charge = Column(Boolean, default=False)
    
    # Metadata
    source = Column(String(20), nullable=False)  # gstn_api, manual_upload
    raw_data = Column(JSON, nullable=True)
    is_reconciled = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="gstr_records")
    reconciliation_results = relationship(
        "ReconciliationResult", back_populates="gstr_record", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_gstr_org_period", "organization_id", "return_period"),
        Index("idx_gstr_seller_no", "seller_gstin", "invoice_no"),
    )


class ReconciliationResult(Base):
    """Reconciliation match results."""

    __tablename__ = "reconciliation_results"

    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    invoice_id = Column(String, ForeignKey("gst_invoices.id", ondelete="CASCADE"), nullable=True)
    gstr_record_id = Column(String, ForeignKey("gstr_records.id", ondelete="CASCADE"), nullable=True)
    
    # Reconciliation details
    reconciliation_date = Column(DateTime, nullable=False, server_default=func.now())
    return_period = Column(String(7), nullable=False, index=True)  # MMYYYY
    match_status = Column(SQLEnum(MatchStatus), nullable=False, index=True)
    mismatch_type = Column(SQLEnum(MismatchType), nullable=True)
    
    # Mismatch details
    amount_difference = Column(Numeric(15, 2), nullable=True)
    date_difference_days = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    
    # Resolution
    is_resolved = Column(Boolean, default=False)
    resolved_by = Column(String, nullable=True)  # user_id who resolved
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    # Risk assessment
    risk_score = Column(Integer, default=0)  # 0-100 score
    itc_at_risk = Column(Numeric(15, 2), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="reconciliation_results")
    invoice = relationship("Invoice", back_populates="reconciliation_results")
    gstr_record = relationship("GSTRRecord", back_populates="reconciliation_results")

    __table_args__ = (
        Index("idx_recon_org_period", "organization_id", "return_period"),
        Index("idx_recon_status", "match_status"),
        Index("idx_recon_resolved", "is_resolved"),
    )


class GSTR3BReport(Base):
    """Generated GSTR-3B reports."""

    __tablename__ = "gstr3b_reports"

    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    
    # Report details
    return_period = Column(String(7), nullable=False, index=True)  # MMYYYY
    financial_year = Column(String(7), nullable=False)  # 2024-25
    
    # Table 3: Tax liability
    outward_taxable_supplies = Column(JSON, nullable=True)  # By tax rate
    outward_zero_rated = Column(Numeric(15, 2), default=0)
    outward_exempt = Column(Numeric(15, 2), default=0)
    
    # Table 4: ITC
    itc_import_goods = Column(Numeric(15, 2), default=0)
    itc_import_services = Column(Numeric(15, 2), default=0)
    itc_inward_supplies = Column(Numeric(15, 2), default=0)
    itc_inward_reverse_charge = Column(Numeric(15, 2), default=0)
    itc_total = Column(Numeric(15, 2), default=0)
    itc_reversal = Column(Numeric(15, 2), default=0)
    itc_net = Column(Numeric(15, 2), default=0)
    
    # Table 5: Interest and late fees
    interest = Column(Numeric(15, 2), default=0)
    late_fee = Column(Numeric(15, 2), default=0)
    
    # Table 6: Payment
    total_tax_liability = Column(Numeric(15, 2), default=0)
    tax_paid_cash = Column(Numeric(15, 2), default=0)
    tax_paid_itc = Column(Numeric(15, 2), default=0)
    
    # Status
    is_filed = Column(Boolean, default=False)
    filing_date = Column(DateTime, nullable=True)
    acknowledgement_no = Column(String(50), nullable=True)
    
    # Export formats
    json_export_path = Column(Text, nullable=True)
    excel_export_path = Column(Text, nullable=True)
    calculated_data = Column(JSON, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="gstr3b_reports")

    __table_args__ = (
        Index("idx_gstr3b_org_period", "organization_id", "return_period", unique=True),
    )


class Deadline(Base):
    """GST filing deadlines."""

    __tablename__ = "deadlines"

    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    
    # Deadline details
    return_type = Column(String(20), nullable=False)  # GSTR-1, GSTR-2A, GSTR-2B, GSTR-3B
    return_period = Column(String(7), nullable=False)  # MMYYYY
    due_date = Column(DateTime, nullable=False, index=True)
    
    # Status
    status = Column(SQLEnum(DeadlineStatus), default=DeadlineStatus.UPCOMING, nullable=False, index=True)
    is_filed = Column(Boolean, default=False)
    filed_date = Column(DateTime, nullable=True)
    filing_reference = Column(String(100), nullable=True)
    
    # Risk assessment
    risk_score = Column(Integer, default=0)  # 0-100
    itc_at_risk = Column(Numeric(15, 2), nullable=True)
    penalty_estimated = Column(Numeric(15, 2), nullable=True)
    
    # Reminders
    reminder_sent_7days = Column(Boolean, default=False)
    reminder_sent_3days = Column(Boolean, default=False)
    reminder_sent_1day = Column(Boolean, default=False)
    reminder_sent_due = Column(Boolean, default=False)
    
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="deadlines")
    reminders = relationship("Reminder", back_populates="deadline", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_deadline_org_period", "organization_id", "return_period", "return_type"),
        Index("idx_deadline_due_date", "due_date"),
        Index("idx_deadline_status", "status"),
    )


class Reminder(Base):
    """Scheduled reminders for deadlines."""

    __tablename__ = "reminders"

    id = Column(String, primary_key=True, default=generate_uuid)
    deadline_id = Column(String, ForeignKey("deadlines.id", ondelete="CASCADE"), nullable=False)
    
    # Reminder details
    reminder_type = Column(String(20), nullable=False)  # email, sms, whatsapp
    scheduled_date = Column(DateTime, nullable=False, index=True)
    days_before = Column(Integer, nullable=False)  # 7, 3, 1, 0
    
    # Status
    is_sent = Column(Boolean, default=False)
    sent_at = Column(DateTime, nullable=True)
    send_attempts = Column(Integer, default=0)
    last_error = Column(Text, nullable=True)
    
    # Content
    subject = Column(String(255), nullable=True)
    message = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    deadline = relationship("Deadline", back_populates="reminders")

    __table_args__ = (
        Index("idx_reminder_scheduled", "scheduled_date", "is_sent"),
    )


# Add relationships to User model (will be imported in user.py)
from app.models.user import User

User.organizations = relationship("Organization", back_populates="user")

