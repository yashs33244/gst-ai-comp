"""GSTR-3B generation service."""
import json
from typing import Dict, Any
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.gst import Invoice, GSTR3BReport, MatchStatus, ReconciliationResult
from app.config import settings
from app.lib.logger import get_logger

logger = get_logger(__name__)


class GSTR3BService:
    """Service for generating GSTR-3B reports."""

    def __init__(self):
        """Initialize GSTR-3B service."""
        self.export_dir = Path(settings.upload_storage_path) / "gstr3b_exports"
        self.export_dir.mkdir(parents=True, exist_ok=True)

    async def generate_report(
        self,
        db: Session,
        organization_id: str,
        return_period: str,
        financial_year: str
    ) -> GSTR3BReport:
        """Generate GSTR-3B report for a period."""
        try:
            logger.info("generating_gstr3b", org_id=organization_id, period=return_period)
            
            # Get reconciled invoices
            reconciled_invoices = self._get_reconciled_invoices(db, organization_id, return_period)
            
            # Calculate ITC
            itc_calculations = self._calculate_itc(reconciled_invoices)
            
            # Calculate tax liability
            tax_liability = self._calculate_tax_liability(reconciled_invoices)
            
            # Create or update report
            report = db.query(GSTR3BReport).filter(
                GSTR3BReport.organization_id == organization_id,
                GSTR3BReport.return_period == return_period
            ).first()
            
            if not report:
                report = GSTR3BReport(
                    organization_id=organization_id,
                    return_period=return_period,
                    financial_year=financial_year
                )
                db.add(report)
            
            # Update report values
            report.itc_inward_supplies = itc_calculations['inward_supplies']
            report.itc_total = itc_calculations['total']
            report.itc_reversal = itc_calculations['reversal']
            report.itc_net = itc_calculations['net']
            report.outward_taxable_supplies = tax_liability
            report.total_tax_liability = itc_calculations['total']
            report.calculated_data = {
                'itc_breakdown': itc_calculations,
                'tax_breakdown': tax_liability
            }
            
            db.commit()
            db.refresh(report)
            
            # Generate exports
            await self._generate_json_export(report)
            
            logger.info("gstr3b_generated", report_id=report.id, period=return_period)
            return report
            
        except Exception as e:
            db.rollback()
            logger.error("gstr3b_generation_failed", error=str(e))
            raise

    def _get_reconciled_invoices(
        self,
        db: Session,
        organization_id: str,
        return_period: str
    ) -> list:
        """Get all reconciled invoices for period."""
        # Get invoice IDs from reconciliation results
        matched_results = db.query(ReconciliationResult).filter(
            ReconciliationResult.organization_id == organization_id,
            ReconciliationResult.return_period == return_period,
            ReconciliationResult.match_status == MatchStatus.MATCHED
        ).all()
        
        invoice_ids = [r.invoice_id for r in matched_results if r.invoice_id]
        
        if not invoice_ids:
            return []
        
        invoices = db.query(Invoice).filter(Invoice.id.in_(invoice_ids)).all()
        return invoices

    def _calculate_itc(self, invoices: list) -> Dict[str, Decimal]:
        """Calculate ITC values."""
        itc_inward = Decimal("0")
        
        for inv in invoices:
            if inv.itc_eligible:
                if inv.cgst_amount:
                    itc_inward += inv.cgst_amount
                if inv.sgst_amount:
                    itc_inward += inv.sgst_amount
                if inv.igst_amount:
                    itc_inward += inv.igst_amount
        
        # Simplified - no reversals in MVP
        itc_reversal = Decimal("0")
        itc_net = itc_inward - itc_reversal
        
        return {
            'inward_supplies': itc_inward,
            'total': itc_inward,
            'reversal': itc_reversal,
            'net': itc_net
        }

    def _calculate_tax_liability(self, invoices: list) -> Dict[str, Any]:
        """Calculate tax liability by rate."""
        tax_by_rate = {}
        
        for inv in invoices:
            # Determine tax rate
            rate = None
            if inv.cgst_rate:
                rate = float(inv.cgst_rate * 2)  # CGST+SGST
            elif inv.igst_rate:
                rate = float(inv.igst_rate)
            
            if rate:
                rate_key = f"{rate}%"
                if rate_key not in tax_by_rate:
                    tax_by_rate[rate_key] = {
                        'taxable_value': Decimal("0"),
                        'tax_amount': Decimal("0")
                    }
                
                tax_by_rate[rate_key]['taxable_value'] += inv.taxable_value
                
                tax_amount = Decimal("0")
                if inv.cgst_amount:
                    tax_amount += inv.cgst_amount
                if inv.sgst_amount:
                    tax_amount += inv.sgst_amount
                if inv.igst_amount:
                    tax_amount += inv.igst_amount
                
                tax_by_rate[rate_key]['tax_amount'] += tax_amount
        
        # Convert Decimal to float for JSON serialization
        for rate_key in tax_by_rate:
            tax_by_rate[rate_key]['taxable_value'] = float(tax_by_rate[rate_key]['taxable_value'])
            tax_by_rate[rate_key]['tax_amount'] = float(tax_by_rate[rate_key]['tax_amount'])
        
        return tax_by_rate

    async def _generate_json_export(self, report: GSTR3BReport):
        """Generate JSON export file."""
        try:
            export_data = {
                'gstin': report.organization.gstin,
                'ret_period': report.return_period,
                'financial_year': report.financial_year,
                'table_4': {
                    'itc_inward_supplies': float(report.itc_inward_supplies),
                    'itc_total': float(report.itc_total),
                    'itc_net': float(report.itc_net)
                },
                'table_5': report.outward_taxable_supplies,
                'total_tax_liability': float(report.total_tax_liability)
            }
            
            filename = f"gstr3b_{report.organization.gstin}_{report.return_period}.json"
            file_path = self.export_dir / filename
            
            with open(file_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            report.json_export_path = str(file_path)
            
            logger.info("gstr3b_json_exported", file_path=str(file_path))
            
        except Exception as e:
            logger.error("gstr3b_export_failed", error=str(e))
            raise


_gstr3b_service = None


def get_gstr3b_service() -> GSTR3BService:
    """Get GSTR-3B service singleton."""
    global _gstr3b_service
    if _gstr3b_service is None:
        _gstr3b_service = GSTR3BService()
    return _gstr3b_service

