"""Field extraction service for invoice data."""
import re
from datetime import datetime
from typing import Optional, Dict, Any, List
from decimal import Decimal

from app.lib.logger import get_logger

logger = get_logger(__name__)


class ExtractionService:
    """Service for extracting structured fields from OCR text."""

    # Regex patterns for Indian GST invoices
    GSTIN_PATTERN = r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b'
    HSN_PATTERN = r'\b\d{4,8}\b'
    INVOICE_NO_PATTERNS = [
        r'(?:invoice|bill|inv)[\s#:no.]*([A-Z0-9\-/]+)',
        r'(?:no|number)[\s#:.]*([A-Z0-9\-/]+)',
    ]
    DATE_PATTERNS = [
        r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
        r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',
        r'\b(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})\b',
    ]
    AMOUNT_PATTERN = r'(?:rs\.?|₹)?\s*(\d+(?:,\d+)*(?:\.\d{2})?)'
    
    # GST rate patterns
    GST_RATE_PATTERN = r'(\d+(?:\.\d+)?)%'
    
    # Field keywords for contextual extraction
    SELLER_KEYWORDS = ['seller', 'vendor', 'supplier', 'from', 'bill from']
    BUYER_KEYWORDS = ['buyer', 'customer', 'bill to', 'ship to']
    INVOICE_DATE_KEYWORDS = ['invoice date', 'date', 'bill date', 'dated']
    TAXABLE_VALUE_KEYWORDS = ['taxable value', 'taxable amount', 'assessable value']
    CGST_KEYWORDS = ['cgst', 'central gst']
    SGST_KEYWORDS = ['sgst', 'state gst']
    IGST_KEYWORDS = ['igst', 'integrated gst']
    TOTAL_KEYWORDS = ['total', 'grand total', 'net amount', 'amount payable']

    def __init__(self):
        """Initialize extraction service."""
        pass

    def extract_gstin(self, text: str) -> List[str]:
        """
        Extract GSTIN numbers from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            List of found GSTIN numbers
        """
        gstins = re.findall(self.GSTIN_PATTERN, text, re.IGNORECASE)
        
        # Validate GSTIN format
        valid_gstins = []
        for gstin in gstins:
            if self._validate_gstin(gstin):
                valid_gstins.append(gstin)
        
        logger.info("gstins_extracted", count=len(valid_gstins))
        return valid_gstins

    def _validate_gstin(self, gstin: str) -> bool:
        """
        Validate GSTIN format and checksum.
        
        Args:
            gstin: GSTIN string
            
        Returns:
            True if valid
        """
        if len(gstin) != 15:
            return False
        
        # Basic format validation
        if not re.match(r'^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}$', gstin):
            return False
        
        return True

    def extract_invoice_number(self, text: str) -> Optional[str]:
        """
        Extract invoice number from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            Invoice number or None
        """
        for pattern in self.INVOICE_NO_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Return the first match that looks reasonable
                for match in matches:
                    if len(match) >= 3 and len(match) <= 50:
                        logger.info("invoice_number_extracted", invoice_no=match)
                        return match.strip()
        
        logger.warning("invoice_number_not_found")
        return None

    def extract_dates(self, text: str) -> List[datetime]:
        """
        Extract dates from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            List of parsed datetime objects
        """
        dates = []
        
        for pattern in self.DATE_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                parsed_date = self._parse_date(match)
                if parsed_date:
                    dates.append(parsed_date)
        
        logger.info("dates_extracted", count=len(dates))
        return dates

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """
        Parse date string to datetime.
        
        Args:
            date_str: Date string
            
        Returns:
            Parsed datetime or None
        """
        date_formats = [
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%d/%m/%y',
            '%d-%m-%y',
            '%Y-%m-%d',
            '%d %b %Y',
            '%d %B %Y',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return None

    def extract_invoice_date(self, text: str) -> Optional[datetime]:
        """
        Extract invoice date specifically by looking near date keywords.
        
        Args:
            text: OCR extracted text
            
        Returns:
            Invoice date or None
        """
        lines = text.split('\n')
        
        for line in lines:
            # Check if line contains date keywords
            if any(keyword in line.lower() for keyword in self.INVOICE_DATE_KEYWORDS):
                dates = self.extract_dates(line)
                if dates:
                    logger.info("invoice_date_extracted", date=dates[0])
                    return dates[0]
        
        # Fallback: return first date found
        dates = self.extract_dates(text)
        if dates:
            return dates[0]
        
        logger.warning("invoice_date_not_found")
        return None

    def extract_amounts(self, text: str) -> List[Decimal]:
        """
        Extract monetary amounts from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            List of amounts as Decimal
        """
        amounts = []
        matches = re.findall(self.AMOUNT_PATTERN, text, re.IGNORECASE)
        
        for match in matches:
            try:
                # Remove commas and convert to Decimal
                amount_str = match.replace(',', '')
                amount = Decimal(amount_str)
                if amount > 0:
                    amounts.append(amount)
            except Exception:
                continue
        
        logger.info("amounts_extracted", count=len(amounts))
        return amounts

    def extract_hsn_codes(self, text: str) -> List[str]:
        """
        Extract HSN codes from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            List of HSN codes
        """
        lines = text.split('\n')
        hsn_codes = []
        
        for line in lines:
            if 'hsn' in line.lower():
                # Extract 4-8 digit numbers from this line
                matches = re.findall(self.HSN_PATTERN, line)
                for match in matches:
                    if 4 <= len(match) <= 8:
                        hsn_codes.append(match)
        
        logger.info("hsn_codes_extracted", count=len(hsn_codes))
        return list(set(hsn_codes))  # Remove duplicates

    def extract_gst_rates(self, text: str) -> Dict[str, List[Decimal]]:
        """
        Extract GST rates from text.
        
        Args:
            text: OCR extracted text
            
        Returns:
            Dict with cgst, sgst, igst rates
        """
        rates = {
            'cgst': [],
            'sgst': [],
            'igst': []
        }
        
        lines = text.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            
            # Extract rate percentages
            rate_matches = re.findall(self.GST_RATE_PATTERN, line)
            
            for rate_str in rate_matches:
                try:
                    rate = Decimal(rate_str)
                    
                    if any(keyword in line_lower for keyword in self.CGST_KEYWORDS):
                        rates['cgst'].append(rate)
                    elif any(keyword in line_lower for keyword in self.SGST_KEYWORDS):
                        rates['sgst'].append(rate)
                    elif any(keyword in line_lower for keyword in self.IGST_KEYWORDS):
                        rates['igst'].append(rate)
                except Exception:
                    continue
        
        logger.info("gst_rates_extracted", cgst=len(rates['cgst']), sgst=len(rates['sgst']), igst=len(rates['igst']))
        return rates

    def extract_structured_data(
        self, 
        text: str, 
        ocr_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract all structured data from invoice text.
        
        Args:
            text: OCR extracted text
            ocr_data: Detailed OCR data with positions
            
        Returns:
            Dictionary with extracted fields
        """
        try:
            # Extract all GSTINs
            gstins = self.extract_gstin(text)
            seller_gstin = gstins[0] if gstins else None
            buyer_gstin = gstins[1] if len(gstins) > 1 else None
            
            # Extract invoice details
            invoice_no = self.extract_invoice_number(text)
            invoice_date = self.extract_invoice_date(text)
            
            # Extract HSN codes
            hsn_codes = self.extract_hsn_codes(text)
            
            # Extract amounts
            amounts = self.extract_amounts(text)
            
            # Extract GST rates
            gst_rates = self.extract_gst_rates(text)
            
            # Try to identify specific amounts (taxable value, GST amounts, total)
            taxable_value = self._find_amount_near_keyword(text, self.TAXABLE_VALUE_KEYWORDS, amounts)
            total_value = self._find_amount_near_keyword(text, self.TOTAL_KEYWORDS, amounts)
            
            # If we found GST rates, estimate tax amounts
            cgst_amount = None
            sgst_amount = None
            igst_amount = None
            
            if taxable_value:
                if gst_rates['cgst']:
                    cgst_rate = gst_rates['cgst'][0]
                    cgst_amount = taxable_value * cgst_rate / 100
                if gst_rates['sgst']:
                    sgst_rate = gst_rates['sgst'][0]
                    sgst_amount = taxable_value * sgst_rate / 100
                if gst_rates['igst']:
                    igst_rate = gst_rates['igst'][0]
                    igst_amount = taxable_value * igst_rate / 100
            
            result = {
                'seller_gstin': seller_gstin,
                'buyer_gstin': buyer_gstin,
                'invoice_no': invoice_no,
                'invoice_date': invoice_date.isoformat() if invoice_date else None,
                'hsn_code': hsn_codes[0] if hsn_codes else None,
                'hsn_codes_all': hsn_codes,
                'taxable_value': float(taxable_value) if taxable_value else None,
                'cgst_rate': float(gst_rates['cgst'][0]) if gst_rates['cgst'] else None,
                'cgst_amount': float(cgst_amount) if cgst_amount else None,
                'sgst_rate': float(gst_rates['sgst'][0]) if gst_rates['sgst'] else None,
                'sgst_amount': float(sgst_amount) if sgst_amount else None,
                'igst_rate': float(gst_rates['igst'][0]) if gst_rates['igst'] else None,
                'igst_amount': float(igst_amount) if igst_amount else None,
                'total_value': float(total_value) if total_value else None,
                'all_amounts': [float(amt) for amt in amounts],
            }
            
            logger.info("structured_data_extracted", fields_found=sum(1 for v in result.values() if v))
            return result
            
        except Exception as e:
            logger.error("structured_extraction_failed", error=str(e))
            raise

    def _find_amount_near_keyword(
        self, 
        text: str, 
        keywords: List[str], 
        amounts: List[Decimal]
    ) -> Optional[Decimal]:
        """
        Find amount appearing near specific keywords.
        
        Args:
            text: OCR text
            keywords: List of keywords to search for
            amounts: List of extracted amounts
            
        Returns:
            Best matching amount or None
        """
        lines = text.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in keywords):
                # Find amounts in this line
                line_amounts = self.extract_amounts(line)
                if line_amounts:
                    return line_amounts[0]
        
        return None

    def calculate_confidence_score(
        self, 
        extracted_data: Dict[str, Any], 
        ocr_confidence: float
    ) -> float:
        """
        Calculate overall confidence score for extracted data.
        
        Args:
            extracted_data: Extracted structured data
            ocr_confidence: OCR confidence from Tesseract
            
        Returns:
            Confidence score (0-100)
        """
        # Required fields and their weights
        required_fields = {
            'seller_gstin': 0.25,
            'invoice_no': 0.20,
            'invoice_date': 0.15,
            'taxable_value': 0.20,
            'total_value': 0.20,
        }
        
        field_score = 0
        for field, weight in required_fields.items():
            if extracted_data.get(field):
                field_score += weight
        
        # Combine with OCR confidence
        final_score = (field_score * 0.6 + (ocr_confidence / 100) * 0.4) * 100
        
        logger.info("confidence_calculated", score=round(final_score, 2))
        return round(final_score, 2)


# Singleton instance
_extraction_service: Optional[ExtractionService] = None


def get_extraction_service() -> ExtractionService:
    """Get extraction service singleton instance."""
    global _extraction_service
    if _extraction_service is None:
        _extraction_service = ExtractionService()
    return _extraction_service

