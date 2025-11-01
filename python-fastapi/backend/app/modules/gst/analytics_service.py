"""Analytics service for dashboard metrics."""
from typing import Dict, Any, List
from decimal import Decimal
from datetime import datetime, timedelta

from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.gst import (
    Invoice, ReconciliationResult, Deadline,
    MatchStatus, DeadlineStatus
)
from app.lib.logger import get_logger

logger = get_logger(__name__)


class AnalyticsService:
    """Service for generating dashboard analytics."""

    async def get_dashboard_summary(
        self,
        db: Session,
        organization_id: str
    ) -> Dict[str, Any]:
        """Get dashboard summary statistics."""
        try:
            # Total ITC available (from matched invoices)
            matched_results = db.query(ReconciliationResult).filter(
                ReconciliationResult.organization_id == organization_id,
                ReconciliationResult.match_status == MatchStatus.MATCHED
            ).all()
            
            matched_invoice_ids = [r.invoice_id for r in matched_results if r.invoice_id]
            
            total_itc = Decimal("0")
            if matched_invoice_ids:
                invoices = db.query(Invoice).filter(Invoice.id.in_(matched_invoice_ids)).all()
                for inv in invoices:
                    if inv.cgst_amount:
                        total_itc += inv.cgst_amount
                    if inv.sgst_amount:
                        total_itc += inv.sgst_amount
                    if inv.igst_amount:
                        total_itc += inv.igst_amount
            
            # Potential ITC lost
            potential_lost = db.query(func.sum(ReconciliationResult.itc_at_risk)).filter(
                ReconciliationResult.organization_id == organization_id,
                ReconciliationResult.match_status.in_([
                    MatchStatus.UNMATCHED_INVOICE,
                    MatchStatus.PARTIAL
                ])
            ).scalar() or Decimal("0")
            
            # Invoice counts
            total_invoices = db.query(func.count(Invoice.id)).filter(
                Invoice.organization_id == organization_id
            ).scalar() or 0
            
            reconciled_invoices = db.query(func.count(Invoice.id)).filter(
                Invoice.organization_id == organization_id,
                Invoice.is_reconciled == True
            ).scalar() or 0
            
            unreconciled = total_invoices - reconciled_invoices
            match_rate = (reconciled_invoices / total_invoices * 100) if total_invoices > 0 else 0
            
            # Deadlines
            upcoming_deadlines = db.query(func.count(Deadline.id)).filter(
                Deadline.organization_id == organization_id,
                Deadline.status.in_([DeadlineStatus.UPCOMING, DeadlineStatus.DUE_SOON])
            ).scalar() or 0
            
            overdue_deadlines = db.query(func.count(Deadline.id)).filter(
                Deadline.organization_id == organization_id,
                Deadline.status == DeadlineStatus.OVERDUE
            ).scalar() or 0
            
            # Top mismatches
            top_mismatches = db.query(ReconciliationResult).filter(
                ReconciliationResult.organization_id == organization_id,
                ReconciliationResult.match_status != MatchStatus.MATCHED
            ).order_by(desc(ReconciliationResult.risk_score)).limit(5).all()
            
            top_mismatches_data = []
            for result in top_mismatches:
                top_mismatches_data.append({
                    'id': result.id,
                    'invoice_id': result.invoice_id,
                    'match_status': result.match_status.value,
                    'mismatch_type': result.mismatch_type.value if result.mismatch_type else None,
                    'risk_score': result.risk_score,
                    'itc_at_risk': float(result.itc_at_risk) if result.itc_at_risk else 0
                })
            
            return {
                'total_itc_available': float(total_itc),
                'potential_itc_lost': float(potential_lost),
                'total_invoices': total_invoices,
                'reconciled_invoices': reconciled_invoices,
                'unreconciled_invoices': unreconciled,
                'match_rate': round(match_rate, 2),
                'upcoming_deadlines_count': upcoming_deadlines,
                'overdue_deadlines_count': overdue_deadlines,
                'top_mismatches': top_mismatches_data
            }
            
        except Exception as e:
            logger.error("dashboard_summary_failed", error=str(e))
            raise


_analytics_service = None


def get_analytics_service() -> AnalyticsService:
    """Get analytics service singleton."""
    global _analytics_service
    if _analytics_service is None:
        _analytics_service = AnalyticsService()
    return _analytics_service

