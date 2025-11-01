"""OCR service for invoice text extraction using Tesseract."""
import io
import os
from typing import Optional, Dict, Any, Tuple
from pathlib import Path

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from pdf2image import convert_from_path, convert_from_bytes
import numpy as np

from app.config import settings
from app.lib.logger import get_logger

logger = get_logger(__name__)


class OCRService:
    """OCR service for extracting text from invoice images."""

    def __init__(self):
        """Initialize OCR service."""
        if settings.tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path
        self.language = settings.ocr_language
        self.confidence_threshold = settings.ocr_confidence_threshold

    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR accuracy.
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert to grayscale
            if image.mode != "L":
                image = image.convert("L")
            
            # Increase contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            
            # Increase sharpness
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.5)
            
            # Apply slight denoise
            image = image.filter(ImageFilter.MedianFilter(size=3))
            
            # Resize if too small (minimum 1000px width for better accuracy)
            width, height = image.size
            if width < 1000:
                scale_factor = 1000 / width
                new_size = (int(width * scale_factor), int(height * scale_factor))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            logger.info("image_preprocessed", width=image.size[0], height=image.size[1])
            return image
            
        except Exception as e:
            logger.error("image_preprocessing_failed", error=str(e))
            raise

    def extract_text_from_image(
        self, 
        image: Image.Image, 
        preprocess: bool = True
    ) -> Tuple[str, float, Dict[str, Any]]:
        """
        Extract text from image using Tesseract OCR.
        
        Args:
            image: PIL Image object
            preprocess: Whether to preprocess the image
            
        Returns:
            Tuple of (extracted_text, average_confidence, detailed_data)
        """
        try:
            if preprocess:
                image = self.preprocess_image(image)
            
            # Get detailed OCR data with bounding boxes and confidence
            ocr_data = pytesseract.image_to_data(
                image, 
                lang=self.language, 
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text
            text = pytesseract.image_to_string(image, lang=self.language)
            
            # Calculate average confidence
            confidences = [
                float(conf) for conf in ocr_data['conf'] 
                if str(conf) != '-1'
            ]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            logger.info(
                "ocr_extraction_complete",
                text_length=len(text),
                avg_confidence=round(avg_confidence, 2)
            )
            
            return text, avg_confidence, ocr_data
            
        except Exception as e:
            logger.error("ocr_extraction_failed", error=str(e))
            raise

    def extract_from_pdf(
        self, 
        pdf_path: str, 
        first_page_only: bool = True
    ) -> Tuple[str, float, Dict[str, Any]]:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            first_page_only: Extract only first page (invoices are usually 1 page)
            
        Returns:
            Tuple of (extracted_text, average_confidence, detailed_data)
        """
        try:
            # Convert PDF to images
            if first_page_only:
                images = convert_from_path(pdf_path, first_page=1, last_page=1, dpi=300)
            else:
                images = convert_from_path(pdf_path, dpi=300)
            
            logger.info("pdf_converted_to_images", page_count=len(images))
            
            # Extract text from all pages
            all_text = []
            all_confidences = []
            combined_data = {
                'text': [],
                'conf': [],
                'left': [],
                'top': [],
                'width': [],
                'height': []
            }
            
            for idx, image in enumerate(images):
                text, confidence, data = self.extract_text_from_image(image)
                all_text.append(text)
                all_confidences.append(confidence)
                
                # Combine data from all pages
                for key in combined_data:
                    combined_data[key].extend(data[key])
            
            combined_text = "\n\n".join(all_text)
            avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0
            
            return combined_text, avg_confidence, combined_data
            
        except Exception as e:
            logger.error("pdf_ocr_failed", error=str(e), pdf_path=pdf_path)
            raise

    def extract_from_bytes(
        self, 
        file_bytes: bytes, 
        file_type: str
    ) -> Tuple[str, float, Dict[str, Any]]:
        """
        Extract text from file bytes.
        
        Args:
            file_bytes: File content as bytes
            file_type: File extension (jpg, png, pdf, etc.)
            
        Returns:
            Tuple of (extracted_text, average_confidence, detailed_data)
        """
        try:
            file_type = file_type.lower().replace(".", "")
            
            if file_type == "pdf":
                images = convert_from_bytes(file_bytes, dpi=300, first_page=1, last_page=1)
                image = images[0] if images else None
                if not image:
                    raise ValueError("No pages found in PDF")
                return self.extract_text_from_image(image)
            else:
                # Image file
                image = Image.open(io.BytesIO(file_bytes))
                return self.extract_text_from_image(image)
                
        except Exception as e:
            logger.error("bytes_ocr_failed", error=str(e), file_type=file_type)
            raise

    def get_word_boxes(self, ocr_data: Dict[str, Any]) -> list[Dict[str, Any]]:
        """
        Extract word bounding boxes from OCR data.
        
        Args:
            ocr_data: Detailed OCR data from Tesseract
            
        Returns:
            List of word boxes with text, confidence, and coordinates
        """
        boxes = []
        n_boxes = len(ocr_data['text'])
        
        for i in range(n_boxes):
            if int(ocr_data['conf'][i]) > 0:  # Filter out low confidence detections
                boxes.append({
                    'text': ocr_data['text'][i],
                    'confidence': float(ocr_data['conf'][i]),
                    'left': int(ocr_data['left'][i]),
                    'top': int(ocr_data['top'][i]),
                    'width': int(ocr_data['width'][i]),
                    'height': int(ocr_data['height'][i]),
                    'page': int(ocr_data.get('page_num', [0])[i]) if 'page_num' in ocr_data else 0
                })
        
        return boxes


# Singleton instance
_ocr_service: Optional[OCRService] = None


def get_ocr_service() -> OCRService:
    """Get OCR service singleton instance."""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service

