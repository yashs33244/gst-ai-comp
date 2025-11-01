"""Reconciliation engine for matching invoices with GSTR data."""
from typing import List, Tuple, Dict, Any
from decimal import Decimal
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.gst import (
    Invoice, GSTRRecord, ReconciliationResult,
    MatchStatus, MismatchType
)
from app.modules.gst import reconciliation_rules as rules
from app.lib.logger import get_logger

logger = get_logger(__name__)


class ReconciliationEngine:
    """Engine for reconciling invoices with GSTR data."""

    def __init__(self):
        """Initialize reconciliation engine."""
        pass

    async def run_reconciliation(
        self,
        db: Session,
        organization_id: str,
        return_period: str
    ) -> Tuple[int, Dict[str, Any]]:
        """
        Run reconciliation for a return period.
        
        Args:
            db: Database session
            organization_id: Organization ID
            return_period: Return period in MMYYYY format
            
        Returns:
            Tuple of (results_count, summary_stats)
        """
        try:
            logger.info("starting_reconciliation", org_id=organization_id, period=return_period)
            
            # Get invoices for the period
            invoices = self._get_invoices_for_period(db, organization_id, return_period)
            
            # Get GSTR records for the period
            gstr_records = self._get_gstr_records_for_period(db, organization_id, return_period)
            
            # Clear existing reconciliation results for this period
            db.query(ReconciliationResult).filter(
                ReconciliationResult.organization_id == organization_id,
                ReconciliationResult.return_period == return_period
            ).delete()
            
            # Match invoices with GSTR records
            matched_count = 0
            unmatched_invoices = []
            unmatched_gstr = list(gstr_records)  # Will remove matched ones
            
            for invoice in invoices:
                match_result = self._find_match(invoice, gstr_records)
                
                if match_result['status'] == MatchStatus.MATCHED:
                    # Exact match found
                    self._create_reconciliation_result(
                        db,
                        organization_id,
                        return_period,
                        invoice,
                        match_result['gstr_record'],
                        MatchStatus.MATCHED,
                        None,
                        None,
                        None
                    )
                    matched_count += 1
                    
                    # Mark both as reconciled
                    invoice.is_reconciled = True
                    match_result['gstr_record'].is_reconciled = True
                    
                    # Remove from unmatched list
                    if match_result['gstr_record'] in unmatched_gstr:
                        unmatched_gstr.remove(match_result['gstr_record'])
                    
                elif match_result['status'] == MatchStatus.PARTIAL:
                    # Partial match with mismatches
                    self._create_reconciliation_result(
                        db,
                        organization_id,
                        return_period,
                        invoice,
                        match_result['gstr_record'],
                        MatchStatus.PARTIAL,
                        match_result['mismatch_type'],
                        match_result.get('amount_diff'),
                        match_result.get('date_diff')
                    )
                    
                    # Mark as reconciled but with issues
                    invoice.is_reconciled = True
                    match_result['gstr_record'].is_reconciled = True
                    
                    # Remove from unmatched list
                    if match_result['gstr_record'] in unmatched_gstr:
                        unmatched_gstr.remove(match_result['gstr_record'])
                    
                else:
                    # No match found
                    unmatched_invoices.append(invoice)
            
            # Create results for unmatched invoices
            for invoice in unmatched_invoices:
                self._create_reconciliation_result(
                    db,
                    organization_id,
                    return_period,
                    invoice,
                    None,
                    MatchStatus.UNMATCHED_INVOICE,
                    MismatchType.MISSING_SELLER_FILING,
                    None,
                    None
                )
            
            # Create results for unmatched GSTR records
            for gstr_record in unmatched_gstr:
                self._create_reconciliation_result(
                    db,
                    organization_id,
                    return_period,
                    None,
                    gstr_record,
                    MatchStatus.UNMATCHED_GSTR,
                    None,
                    None,
                    None
                )
            
            db.commit()
            
            # Calculate summary
            summary = self._calculate_summary(db, organization_id, return_period)
            
            logger.info(
                "reconciliation_completed",
                org_id=organization_id,
                period=return_period,
                matched=matched_count,
                unmatched_invoices=len(unmatched_invoices),
                unmatched_gstr=len(unmatched_gstr)
            )
            
            return matched_count + len(unmatched_invoices) + len(unmatched_gstr), summary
            
        except Exception as e:
            db.rollback()
            logger.error("reconciliation_failed", error=str(e), org_id=organization_id, period=return_period)
            raise

    def _get_invoices_for_period(
        self,
        db: Session,
        organization_id: str,
        return_period: str
    ) -> List[Invoice]:
        """Get all invoices for a return period."""
        # Parse return period (MMYYYY)
        month = int(return_period[:2])
        year = int(return_period[2:])
        
        from datetime import date
        period_start = date(year, month, 1)
        
        # Calculate period end (last day of month)
        if month == 12:
            period_end = date(year + 1, 1, 1)
        else:
            period_end = date(year, month + 1, 1)
        
        invoices = db.query(Invoice).filter(
            Invoice.organization_id == organization_id,
            Invoice.invoice_date >= period_start,
            Invoice.invoice_date < period_end
        ).all()
        
        return invoices

    def _get_gstr_records_for_period(
        self,
        db: Session,
        organization_id: str,
        return_period: str
    ) -> List[GSTRRecord]:
        """Get all GSTR records for a return period."""
        records = db.query(GSTRRecord).filter(
            GSTRRecord.organization_id == organization_id,
            GSTRRecord.return_period == return_period
        ).all()
        
        return records

    def _find_match(
        self,
        invoice: Invoice,
        gstr_records: List[GSTRRecord]
    ) -> Dict[str, Any]:
        """
        Find matching GSTR record for an invoice.
        
        Returns:
            Dictionary with status, gstr_record, mismatch_type, amount_diff, date_diff
        """
        for gstr_record in gstr_records:
            # Already matched, skip
            if gstr_record.is_reconciled:
                continue
            
            # Check GSTIN match
            if invoice.seller_gstin != gstr_record.seller_gstin:
                continue
            
            # Check invoice number match
            if invoice.invoice_no != gstr_record.invoice_no:
                continue
            
            # GSTIN and invoice number match, now check for exact or partial match
            
            # Check date match
            date_match = invoice.invoice_date.date() == gstr_record.invoice_date.date()
            date_diff = None
            if not date_match:
                date_diff = rules.calculate_date_difference_days(
                    invoice.invoice_date,
                    gstr_record.invoice_date
                )
            
            # Check amount match
            amount_match = invoice.total_value == gstr_record.total_value
            amount_diff = None
            if not amount_match:
                amount_diff = abs(invoice.total_value - gstr_record.total_value)
            
            # Determine match status
            if date_match and amount_match:
                # Exact match
                return {
                    'status': MatchStatus.MATCHED,
                    'gstr_record': gstr_record,
                    'mismatch_type': None,
                    'amount_diff': None,
                    'date_diff': None
                }
            else:
                # Partial match with mismatches
                mismatch_type = None
                
                if not date_match and rules.is_date_mismatch(invoice.invoice_date, gstr_record.invoice_date):
                    mismatch_type = MismatchType.DATE_MISMATCH
                elif not amount_match and rules.is_amount_mismatch(invoice.total_value, gstr_record.total_value):
                    mismatch_type = MismatchType.AMOUNT_MISMATCH
                
                return {
                    'status': MatchStatus.PARTIAL,
                    'gstr_record': gstr_record,
                    'mismatch_type': mismatch_type,
                    'amount_diff': amount_diff,
                    'date_diff': date_diff
                }
        
        # No match found
        return {
            'status': MatchStatus.UNMATCHED_INVOICE,
            'gstr_record': None,
            'mismatch_type': None,
            'amount_diff': None,
            'date_diff': None
        }

    def _create_reconciliation_result(
        self,
        db: Session,
        organization_id: str,
        return_period: str,
        invoice: Invoice,
        gstr_record: GSTRRecord,
        match_status: MatchStatus,
        mismatch_type: MismatchType,
        amount_diff: Decimal,
        date_diff: int
    ) -> ReconciliationResult:
        """Create reconciliation result record."""
        # Calculate ITC at risk
        itc_at_risk = None
        if match_status in [MatchStatus.UNMATCHED_INVOICE, MatchStatus.PARTIAL]:
            if invoice:
                # Calculate total ITC
                itc_at_risk = Decimal("0")
                if invoice.cgst_amount:
                    itc_at_risk += invoice.cgst_amount
                if invoice.sgst_amount:
                    itc_at_risk += invoice.sgst_amount
                if invoice.igst_amount:
                    itc_at_risk += invoice.igst_amount
        
        # Calculate risk score
        risk_score = 0
        if mismatch_type:
            risk_score = rules.calculate_risk_score(mismatch_type.value, itc_at_risk or Decimal("0"))
        elif match_status == MatchStatus.UNMATCHED_INVOICE:
            risk_score = rules.calculate_risk_score('missing_seller_filing', itc_at_risk or Decimal("0"))
        
        result = ReconciliationResult(
            organization_id=organization_id,
            invoice_id=invoice.id if invoice else None,
            gstr_record_id=gstr_record.id if gstr_record else None,
            return_period=return_period,
            match_status=match_status,
            mismatch_type=mismatch_type,
            amount_difference=amount_diff,
            date_difference_days=date_diff,
            risk_score=risk_score,
            itc_at_risk=itc_at_risk
        )
        
        db.add(result)
        return result

    def _calculate_summary(
        self,
        db: Session,
        organization_id: str,
        return_period: str
    ) -> Dict[str, Any]:
        """Calculate summary statistics for reconciliation."""
        results = db.query(ReconciliationResult).filter(
            ReconciliationResult.organization_id == organization_id,
            ReconciliationResult.return_period == return_period
        ).all()
        
        total = len(results)
        matched = sum(1 for r in results if r.match_status == MatchStatus.MATCHED)
        partial = sum(1 for r in results if r.match_status == MatchStatus.PARTIAL)
        unmatched_invoice = sum(1 for r in results if r.match_status == MatchStatus.UNMATCHED_INVOICE)
        unmatched_gstr = sum(1 for r in results if r.match_status == MatchStatus.UNMATCHED_GSTR)
        
        total_itc_at_risk = sum(r.itc_at_risk for r in results if r.itc_at_risk)
        
        # Calculate total ITC available from matched invoices
        matched_invoices = [r.invoice_id for r in results if r.match_status == MatchStatus.MATCHED and r.invoice_id]
        total_itc_available = Decimal("0")
        
        if matched_invoices:
            invoices = db.query(Invoice).filter(Invoice.id.in_(matched_invoices)).all()
            for inv in invoices:
                if inv.cgst_amount:
                    total_itc_available += inv.cgst_amount
                if inv.sgst_amount:
                    total_itc_available += inv.sgst_amount
                if inv.igst_amount:
                    total_itc_available += inv.igst_amount
        
        match_rate = (matched / total * 100) if total > 0 else 0
        
        return {
            'total_records': total,
            'matched_count': matched,
            'partial_match_count': partial,
            'unmatched_invoice_count': unmatched_invoice,
            'unmatched_gstr_count': unmatched_gstr,
            'match_rate': round(match_rate, 2),
            'total_itc_available': float(total_itc_available),
            'total_itc_at_risk': float(total_itc_at_risk)
        }


# Singleton instance
_reconciliation_engine: Any = None


def get_reconciliation_engine() -> ReconciliationEngine:
    """Get reconciliation engine singleton instance."""
    global _reconciliation_engine
    if _reconciliation_engine is None:
        _reconciliation_engine = ReconciliationEngine()
    return _reconciliation_engine

