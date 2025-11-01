"""Bulk import service for CSV/XLSX files."""
import pandas as pd
from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Any, Tuple
from io import BytesIO

from app.lib.logger import get_logger
from app.config import settings

logger = get_logger(__name__)


class BulkImportService:
    """Service for bulk importing invoices from CSV/XLSX."""

    REQUIRED_COLUMNS = [
        'seller_gstin',
        'invoice_no',
        'invoice_date',
        'taxable_value',
        'total_value'
    ]

    OPTIONAL_COLUMNS = [
        'seller_name',
        'hsn_code',
        'item_description',
        'cgst_rate',
        'cgst_amount',
        'sgst_rate',
        'sgst_amount',
        'igst_rate',
        'igst_amount',
        'cess_amount',
        'itc_eligible',
        'reverse_charge'
    ]

    def __init__(self):
        """Initialize bulk import service."""
        self.max_rows = settings.bulk_import_max_rows

    async def parse_file(
        self, 
        file_bytes: bytes, 
        file_type: str
    ) -> Tuple[bool, List[Dict[str, Any]], List[str]]:
        """
        Parse CSV or XLSX file.
        
        Args:
            file_bytes: File content as bytes
            file_type: File extension (csv or xlsx)
            
        Returns:
            Tuple of (success, parsed_rows, errors)
        """
        try:
            logger.info("parsing_bulk_file", file_type=file_type, size=len(file_bytes))
            
            # Read file based on type
            if file_type.lower() in ['xlsx', 'xls']:
                df = pd.read_excel(BytesIO(file_bytes))
            elif file_type.lower() == 'csv':
                df = pd.read_csv(BytesIO(file_bytes))
            else:
                return False, [], [f"Unsupported file type: {file_type}"]
            
            # Check row count
            if len(df) > self.max_rows:
                return False, [], [f"File contains {len(df)} rows, maximum is {self.max_rows}"]
            
            # Validate columns
            validation_errors = self._validate_columns(df)
            if validation_errors:
                return False, [], validation_errors
            
            # Parse rows
            rows, row_errors = self._parse_rows(df)
            
            if row_errors:
                logger.warning("bulk_parse_completed_with_errors", error_count=len(row_errors))
            else:
                logger.info("bulk_parse_completed_successfully", row_count=len(rows))
            
            return True, rows, row_errors
            
        except Exception as e:
            logger.error("bulk_parse_failed", error=str(e))
            return False, [], [f"Failed to parse file: {str(e)}"]

    def _validate_columns(self, df: pd.DataFrame) -> List[str]:
        """
        Validate that required columns are present.
        
        Args:
            df: Pandas DataFrame
            
        Returns:
            List of validation errors
        """
        errors = []
        columns = [col.lower().strip() for col in df.columns]
        
        for required_col in self.REQUIRED_COLUMNS:
            if required_col not in columns:
                errors.append(f"Missing required column: {required_col}")
        
        return errors

    def _parse_rows(self, df: pd.DataFrame) -> Tuple[List[Dict[str, Any]], List[str]]:
        """
        Parse DataFrame rows into invoice dictionaries.
        
        Args:
            df: Pandas DataFrame
            
        Returns:
            Tuple of (parsed_rows, errors)
        """
        rows = []
        errors = []
        
        # Normalize column names
        df.columns = [col.lower().strip() for col in df.columns]
        
        for idx, row in df.iterrows():
            try:
                parsed_row = self._parse_single_row(row, idx + 2)  # +2 for header and 0-indexing
                rows.append(parsed_row)
            except Exception as e:
                errors.append(f"Row {idx + 2}: {str(e)}")
        
        return rows, errors

    def _parse_single_row(self, row: pd.Series, row_number: int) -> Dict[str, Any]:
        """
        Parse a single row into invoice data.
        
        Args:
            row: Pandas Series
            row_number: Row number for error reporting
            
        Returns:
            Dictionary with parsed invoice data
        """
        try:
            # Parse invoice date
            invoice_date = self._parse_date(row['invoice_date'], row_number)
            
            # Parse GSTIN
            seller_gstin = str(row['seller_gstin']).strip()
            if len(seller_gstin) != 15:
                raise ValueError(f"Invalid GSTIN format: {seller_gstin}")
            
            # Parse amounts
            taxable_value = self._parse_decimal(row['taxable_value'], 'taxable_value')
            total_value = self._parse_decimal(row['total_value'], 'total_value')
            
            # Build invoice data
            invoice_data = {
                'seller_gstin': seller_gstin,
                'invoice_no': str(row['invoice_no']).strip(),
                'invoice_date': invoice_date,
                'taxable_value': taxable_value,
                'total_value': total_value,
            }
            
            # Add optional fields
            if 'seller_name' in row and pd.notna(row['seller_name']):
                invoice_data['seller_name'] = str(row['seller_name']).strip()
            
            if 'hsn_code' in row and pd.notna(row['hsn_code']):
                invoice_data['hsn_code'] = str(row['hsn_code']).strip()
            
            if 'item_description' in row and pd.notna(row['item_description']):
                invoice_data['item_description'] = str(row['item_description']).strip()
            
            # Parse GST fields
            for field in ['cgst_rate', 'cgst_amount', 'sgst_rate', 'sgst_amount', 
                         'igst_rate', 'igst_amount', 'cess_amount']:
                if field in row and pd.notna(row[field]):
                    invoice_data[field] = self._parse_decimal(row[field], field)
            
            # Parse boolean fields
            if 'itc_eligible' in row and pd.notna(row['itc_eligible']):
                invoice_data['itc_eligible'] = self._parse_boolean(row['itc_eligible'])
            
            if 'reverse_charge' in row and pd.notna(row['reverse_charge']):
                invoice_data['reverse_charge'] = self._parse_boolean(row['reverse_charge'])
            
            return invoice_data
            
        except Exception as e:
            raise ValueError(f"Error parsing row {row_number}: {str(e)}")

    def _parse_date(self, date_value: Any, row_number: int) -> datetime:
        """Parse date value."""
        if pd.isna(date_value):
            raise ValueError(f"Invoice date is required")
        
        if isinstance(date_value, datetime):
            return date_value
        
        # Try parsing string date
        date_str = str(date_value).strip()
        date_formats = [
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%Y-%m-%d',
            '%d/%m/%y',
            '%d-%m-%y',
            '%d %b %Y',
            '%d %B %Y',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        raise ValueError(f"Invalid date format: {date_str}")

    def _parse_decimal(self, value: Any, field_name: str) -> Decimal:
        """Parse decimal value."""
        if pd.isna(value):
            raise ValueError(f"{field_name} is required")
        
        try:
            # Remove commas and convert to Decimal
            if isinstance(value, str):
                value = value.replace(',', '')
            return Decimal(str(value))
        except Exception:
            raise ValueError(f"Invalid number format for {field_name}: {value}")

    def _parse_boolean(self, value: Any) -> bool:
        """Parse boolean value."""
        if pd.isna(value):
            return False
        
        if isinstance(value, bool):
            return value
        
        value_str = str(value).lower().strip()
        return value_str in ['true', '1', 'yes', 'y']

    def generate_template_csv(self) -> str:
        """
        Generate a CSV template for bulk import.
        
        Returns:
            CSV string with headers and example row
        """
        headers = self.REQUIRED_COLUMNS + self.OPTIONAL_COLUMNS
        example_row = {
            'seller_gstin': '27AAPFU0939F1ZV',
            'invoice_no': 'INV-2024-001',
            'invoice_date': '01/01/2024',
            'taxable_value': '10000.00',
            'total_value': '11800.00',
            'seller_name': 'Example Supplier Pvt Ltd',
            'hsn_code': '998314',
            'item_description': 'Software Services',
            'cgst_rate': '9.00',
            'cgst_amount': '900.00',
            'sgst_rate': '9.00',
            'sgst_amount': '900.00',
            'igst_rate': '',
            'igst_amount': '',
            'cess_amount': '0.00',
            'itc_eligible': 'true',
            'reverse_charge': 'false'
        }
        
        df = pd.DataFrame([example_row])
        return df.to_csv(index=False)


# Singleton instance
_bulk_import_service: Any = None


def get_bulk_import_service() -> BulkImportService:
    """Get bulk import service singleton instance."""
    global _bulk_import_service
    if _bulk_import_service is None:
        _bulk_import_service = BulkImportService()
    return _bulk_import_service

