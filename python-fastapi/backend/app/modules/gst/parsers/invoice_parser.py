"""Invoice parser combining OCR and extraction services."""
from typing import Dict, Any, Optional
from pathlib import Path

from app.modules.gst.ocr_service import get_ocr_service
from app.modules.gst.extraction_service import get_extraction_service
from app.lib.logger import get_logger

logger = get_logger(__name__)


class InvoiceParser:
    """Parse invoice images/PDFs to extract structured data."""

    def __init__(self):
        """Initialize invoice parser."""
        self.ocr_service = get_ocr_service()
        self.extraction_service = get_extraction_service()

    async def parse_from_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse invoice from file path.
        
        Args:
            file_path: Path to invoice file
            
        Returns:
            Dictionary with extracted data and metadata
        """
        try:
            file_ext = Path(file_path).suffix.lower()
            
            logger.info("parsing_invoice_file", file_path=file_path, extension=file_ext)
            
            if file_ext == '.pdf':
                text, ocr_confidence, ocr_data = self.ocr_service.extract_from_pdf(file_path)
            else:
                from PIL import Image
                image = Image.open(file_path)
                text, ocr_confidence, ocr_data = self.ocr_service.extract_text_from_image(image)
            
            # Extract structured data
            structured_data = self.extraction_service.extract_structured_data(text, ocr_data)
            
            # Calculate final confidence
            confidence = self.extraction_service.calculate_confidence_score(
                structured_data, 
                ocr_confidence
            )
            
            result = {
                'success': True,
                'extracted_data': structured_data,
                'raw_text': text,
                'ocr_confidence': ocr_confidence,
                'final_confidence': confidence,
                'ocr_data': ocr_data,
                'requires_review': confidence < 70  # Threshold for manual review
            }
            
            logger.info(
                "invoice_parsed_successfully",
                confidence=confidence,
                requires_review=result['requires_review']
            )
            
            return result
            
        except Exception as e:
            logger.error("invoice_parsing_failed", error=str(e), file_path=file_path)
            return {
                'success': False,
                'error': str(e),
                'extracted_data': {},
                'raw_text': '',
                'ocr_confidence': 0,
                'final_confidence': 0,
                'requires_review': True
            }

    async def parse_from_bytes(
        self, 
        file_bytes: bytes, 
        file_type: str
    ) -> Dict[str, Any]:
        """
        Parse invoice from file bytes.
        
        Args:
            file_bytes: File content as bytes
            file_type: File extension (jpg, png, pdf, etc.)
            
        Returns:
            Dictionary with extracted data and metadata
        """
        try:
            logger.info("parsing_invoice_bytes", file_type=file_type, size=len(file_bytes))
            
            # Extract text via OCR
            text, ocr_confidence, ocr_data = self.ocr_service.extract_from_bytes(
                file_bytes, 
                file_type
            )
            
            # Extract structured data
            structured_data = self.extraction_service.extract_structured_data(text, ocr_data)
            
            # Calculate final confidence
            confidence = self.extraction_service.calculate_confidence_score(
                structured_data, 
                ocr_confidence
            )
            
            result = {
                'success': True,
                'extracted_data': structured_data,
                'raw_text': text,
                'ocr_confidence': ocr_confidence,
                'final_confidence': confidence,
                'ocr_data': ocr_data,
                'requires_review': confidence < 70
            }
            
            logger.info(
                "invoice_parsed_successfully",
                confidence=confidence,
                requires_review=result['requires_review']
            )
            
            return result
            
        except Exception as e:
            logger.error("invoice_parsing_failed", error=str(e), file_type=file_type)
            return {
                'success': False,
                'error': str(e),
                'extracted_data': {},
                'raw_text': '',
                'ocr_confidence': 0,
                'final_confidence': 0,
                'requires_review': True
            }


# Singleton instance
_invoice_parser: Optional[InvoiceParser] = None


def get_invoice_parser() -> InvoiceParser:
    """Get invoice parser singleton instance."""
    global _invoice_parser
    if _invoice_parser is None:
        _invoice_parser = InvoiceParser()
    return _invoice_parser

