# GST Compliance System - Testing Documents Checklist

## 📋 Complete List of Required Documents for Testing

---

## 1. **Invoice Images/PDFs for OCR Testing** 📸

### File Requirements:
- **Formats Supported**: JPG, JPEG, PNG, PDF
- **Maximum File Size**: 10 MB per file
- **Recommended Resolution**: 300 DPI or higher for best OCR results

### Required Invoice Types (5-10 samples each):

#### A. Intra-State Invoices (CGST + SGST)
```
Sample filenames:
- intrastate_invoice_001.jpg
- intrastate_invoice_002.png
- intrastate_invoice_003.pdf
```

**Must contain**:
- Seller GSTIN (15 characters)
- Invoice Number
- Invoice Date
- HSN/SAC Code
- Taxable Value
- CGST Rate & Amount (e.g., 9%)
- SGST Rate & Amount (e.g., 9%)
- Total Value

#### B. Inter-State Invoices (IGST)
```
Sample filenames:
- interstate_invoice_001.jpg
- interstate_invoice_002.png
```

**Must contain**:
- Seller GSTIN
- Invoice Number
- Invoice Date
- HSN/SAC Code
- Taxable Value
- IGST Rate & Amount (e.g., 18%)
- Total Value

#### C. Different Tax Rates (5%, 12%, 18%, 28%)
```
Sample filenames:
- invoice_gst_5percent.jpg
- invoice_gst_12percent.jpg
- invoice_gst_18percent.jpg
- invoice_gst_28percent.jpg
```

#### D. Low Quality Images (for OCR confidence testing)
```
Sample filenames:
- low_quality_invoice_blurry.jpg
- low_quality_invoice_dark.jpg
- low_quality_invoice_tilted.jpg
```

#### E. Multi-Page PDF Invoices
```
Sample filenames:
- multipage_invoice_001.pdf (2-5 pages)
```

---

## 2. **Bulk Import CSV Files** 📊

### File Requirements:
- **Format**: CSV or XLSX
- **Maximum Rows**: 1,000 rows per file
- **Encoding**: UTF-8

### CSV Template Structure:

**Required Columns**:
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value
```

**All Columns (Required + Optional)**:
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,seller_name,hsn_code,item_description,cgst_rate,cgst_amount,sgst_rate,sgst_amount,igst_rate,igst_amount,cess_amount,itc_eligible,reverse_charge
```

### Sample CSV Files Needed:

#### A. **Valid Intra-State Invoices** (`invoices_intrastate_valid.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,seller_name,hsn_code,item_description,cgst_rate,cgst_amount,sgst_rate,sgst_amount,igst_rate,igst_amount,cess_amount,itc_eligible,reverse_charge
27AAPFU0939F1ZV,INV-2024-001,01/01/2024,10000.00,11800.00,Acme Corp Pvt Ltd,998314,Software Services,9.00,900.00,9.00,900.00,,,0.00,true,false
27AAPFU0939F1ZV,INV-2024-002,05/01/2024,25000.00,29500.00,Acme Corp Pvt Ltd,998314,Consulting Services,9.00,2250.00,9.00,2250.00,,,0.00,true,false
29BBBBB1234B1Z5,INV-2024-003,10/01/2024,50000.00,59000.00,Tech Solutions Ltd,998313,Cloud Services,9.00,4500.00,9.00,4500.00,,,0.00,true,false
```

#### B. **Valid Inter-State Invoices** (`invoices_interstate_valid.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,seller_name,hsn_code,item_description,cgst_rate,cgst_amount,sgst_rate,sgst_amount,igst_rate,igst_amount,cess_amount,itc_eligible,reverse_charge
09CCCCC5678C1ZX,INV-2024-101,02/01/2024,15000.00,17700.00,Delhi Suppliers Inc,998314,IT Services,,,,18.00,2700.00,0.00,true,false
06DDDDD9012D1ZY,INV-2024-102,08/01/2024,30000.00,35400.00,Haryana Tech Ltd,998313,Hardware,,,,18.00,5400.00,0.00,true,false
```

#### C. **Mixed Tax Rates** (`invoices_mixed_rates.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,seller_name,hsn_code,cgst_rate,cgst_amount,sgst_rate,sgst_amount,igst_rate,igst_amount,itc_eligible
27AAPFU0939F1ZV,INV-001,01/01/2024,10000.00,10500.00,Supplier A,998314,2.5,250.00,2.5,250.00,,,true
27BBBBB1234B1Z5,INV-002,02/01/2024,20000.00,22400.00,Supplier B,998315,6.0,1200.00,6.0,1200.00,,,true
09CCCCC5678C1ZX,INV-003,03/01/2024,30000.00,35400.00,Supplier C,998316,,,,18.0,5400.00,true
19DDDDD9012D1ZY,INV-004,04/01/2024,40000.00,51200.00,Supplier D,998317,,,,28.0,11200.00,true
```

#### D. **Invalid Data (for error testing)** (`invoices_invalid.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value
INVALID_GSTIN,INV-ERR-001,01/01/2024,10000,11800
27AAPFU0939F1ZV,INV-ERR-002,invalid-date,25000,29500
27AAPFU0939F1ZV,INV-ERR-003,01/01/2024,not-a-number,29500
```

#### E. **Large Dataset** (`invoices_bulk_1000.csv`)
- 1,000 rows of valid invoice data
- Mix of intra-state and inter-state
- Various tax rates and dates throughout 2024

---

## 3. **GSTR-2A/2B Data Files** 🔄

### File Requirements:
- **Format**: JSON or CSV
- **Source**: Downloaded from GSTN portal (or manually created)

### A. **GSTR-2A JSON Format** (`gstr2a_jan2024.json`)

```json
{
  "return_period": "012024",
  "gstin": "27AAPFU0939F1ZV",
  "b2b": [
    {
      "ctin": "27AAPFU0939F1ZV",
      "supplier_name": "Acme Corp Pvt Ltd",
      "inv": [
        {
          "inum": "INV-2024-001",
          "idt": "01-01-2024",
          "val": 11800.00,
          "itc": {
            "igst": 0,
            "cgst": 900,
            "sgst": 900,
            "cess": 0
          }
        }
      ]
    }
  ]
}
```

### B. **GSTR-2A CSV Format** (`gstr2a_jan2024.csv`)

```csv
supplier_gstin,supplier_name,invoice_no,invoice_date,taxable_value,cgst_amount,sgst_amount,igst_amount,total_value
27AAPFU0939F1ZV,Acme Corp Pvt Ltd,INV-2024-001,01/01/2024,10000.00,900.00,900.00,0.00,11800.00
27AAPFU0939F1ZV,Acme Corp Pvt Ltd,INV-2024-002,05/01/2024,25000.00,2250.00,2250.00,0.00,29500.00
29BBBBB1234B1Z5,Tech Solutions Ltd,INV-2024-003,10/01/2024,50000.00,4500.00,4500.00,0.00,59000.00
```

### C. **GSTR-2B JSON Format** (`gstr2b_jan2024.json`)

Similar to GSTR-2A but with additional validation fields.

---

## 4. **Test Data for Reconciliation** 🔍

### Matching Scenarios:

#### A. **Perfect Match Data**
- **Your Invoice CSV**: Contains INV-001 dated 01/01/2024, ₹11,800
- **GSTR-2A CSV**: Contains same invoice with matching details
- **Expected Result**: MATCHED status

#### B. **Amount Mismatch Data**
- **Your Invoice CSV**: INV-002 dated 05/01/2024, ₹29,500
- **GSTR-2A CSV**: Same invoice but ₹31,000 (>5% difference)
- **Expected Result**: PARTIAL match, AMOUNT_MISMATCH flag

#### C. **Date Mismatch Data**
- **Your Invoice CSV**: INV-003 dated 10/01/2024
- **GSTR-2A CSV**: Same invoice dated 20/01/2024 (>7 days)
- **Expected Result**: PARTIAL match, DATE_MISMATCH flag

#### D. **Missing in GSTR-2A**
- **Your Invoice CSV**: INV-004 dated 15/01/2024
- **GSTR-2A CSV**: Invoice not present
- **Expected Result**: UNMATCHED_INVOICE, potential ITC risk

#### E. **Extra in GSTR-2A**
- **Your Invoice CSV**: No INV-005
- **GSTR-2A CSV**: Contains INV-005
- **Expected Result**: UNMATCHED_GSTR

---

## 5. **Sample Organizations Data** 🏢

Create these organizations for testing:

### Organization 1: Intra-State Business (Maharashtra)
```json
{
  "gstin": "27AAPFU0939F1ZV",
  "business_name": "Test Company Pvt Ltd",
  "trade_name": "Test Corp",
  "state_code": "27",
  "address": "123 Main St, Mumbai, Maharashtra",
  "industry_type": "IT Services",
  "email": "accounts@testcompany.com",
  "phone": "9876543210"
}
```

### Organization 2: Inter-State Business (Delhi)
```json
{
  "gstin": "07BBBBB1234B1Z5",
  "business_name": "Delhi Enterprises Ltd",
  "state_code": "07",
  "address": "456 Park Road, Delhi",
  "industry_type": "Manufacturing"
}
```

---

## 6. **Return Period Test Data** 📅

Test with multiple return periods:

- **January 2024**: `012024`
- **February 2024**: `022024`
- **March 2024**: `032024`
- **Q1 FY 2024-25**: `042024` to `062024`

---

## 7. **Excel (XLSX) Files** 📑

### A. **Bulk Import Excel** (`invoices_bulk.xlsx`)

Same structure as CSV but in Excel format:
- Sheet 1: "Invoices" (main data)
- Sheet 2: "Instructions" (optional, for documentation)

---

## 8. **Edge Cases & Special Scenarios** ⚠️

### A. **Reverse Charge Invoices** (`invoices_reverse_charge.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,reverse_charge,itc_eligible
27AAPFU0939F1ZV,RC-001,01/01/2024,10000.00,10000.00,true,false
```

### B. **Non-ITC Eligible Invoices** (`invoices_non_itc.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,total_value,itc_eligible
27AAPFU0939F1ZV,NON-ITC-001,01/01/2024,5000.00,5900.00,false
```

### C. **Invoices with CESS** (`invoices_with_cess.csv`)
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,cgst_amount,sgst_amount,cess_amount,total_value
27AAPFU0939F1ZV,CESS-001,01/01/2024,10000.00,900.00,900.00,500.00,12300.00
```

---

## 9. **Authentication Tokens** 🔐

For API testing, you'll need:

### Generate New Token:
```bash
# Login to get fresh token
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password"
  }'
```

**Note**: The token in your curl commands has expired. Generate a new one before testing.

---

## 10. **Test Execution Checklist** ✅

### Phase 1: Basic Setup
- [ ] Create test organization(s)
- [ ] Verify organization ID

### Phase 2: Invoice Upload
- [ ] Test single image upload (good quality)
- [ ] Test single image upload (poor quality)
- [ ] Test PDF upload
- [ ] Test invalid file format (should fail)
- [ ] Test oversized file (>10MB, should fail)

### Phase 3: Bulk Import
- [ ] Import valid CSV (50 rows)
- [ ] Import valid XLSX (100 rows)
- [ ] Import CSV with errors (test error handling)
- [ ] Import large CSV (1000 rows)
- [ ] Download CSV template

### Phase 4: GSTR-2A Sync
- [ ] Upload GSTR-2A JSON file
- [ ] Upload GSTR-2A CSV file
- [ ] Test with empty GSTR data

### Phase 5: Reconciliation
- [ ] Run reconciliation for January 2024
- [ ] Verify matched invoices
- [ ] Verify amount mismatches
- [ ] Verify date mismatches
- [ ] Check unmatched invoices
- [ ] View reconciliation summary

### Phase 6: GSTR-3B Generation
- [ ] Generate GSTR-3B for January 2024
- [ ] Verify ITC calculations
- [ ] Download JSON export
- [ ] Download Excel export

### Phase 7: Dashboard
- [ ] View dashboard summary
- [ ] Check ITC available metric
- [ ] Check potential ITC lost
- [ ] Check match rate percentage
- [ ] View top mismatches

---

## 11. **Minimum Required Documents to Start Testing** 🚀

### **Quick Start Pack** (Minimum 5 files):

1. **1 Invoice Image** (JPG/PNG) - Good quality, clear GSTIN visible
   - Example: `sample_invoice_001.jpg`

2. **1 CSV Bulk Import** - 10-20 valid invoices
   - Example: `invoices_test_jan2024.csv`

3. **1 GSTR-2A CSV** - Matching some of your bulk import invoices
   - Example: `gstr2a_jan2024.csv`

4. **1 Low Quality Invoice** - For OCR confidence testing
   - Example: `invoice_low_quality.jpg`

5. **1 PDF Invoice** - Multi-page if possible
   - Example: `invoice_multipage.pdf`

---

## 12. **Sample Data Generation Scripts** 🔧

You can use these templates to quickly generate test data:

### Python Script to Generate CSV:
```python
import csv
from datetime import datetime, timedelta

def generate_test_invoices(count=100):
    with open('test_invoices.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'seller_gstin', 'invoice_no', 'invoice_date',
            'taxable_value', 'cgst_rate', 'cgst_amount',
            'sgst_rate', 'sgst_amount', 'total_value',
            'seller_name', 'hsn_code', 'itc_eligible'
        ])
        writer.writeheader()
        
        base_date = datetime(2024, 1, 1)
        for i in range(count):
            date = base_date + timedelta(days=i % 30)
            taxable = 10000 + (i * 1000)
            gst_rate = 9
            gst_amount = taxable * gst_rate / 100
            
            writer.writerow({
                'seller_gstin': '27AAPFU0939F1ZV',
                'invoice_no': f'INV-2024-{i+1:04d}',
                'invoice_date': date.strftime('%d/%m/%Y'),
                'taxable_value': f'{taxable:.2f}',
                'cgst_rate': f'{gst_rate:.2f}',
                'cgst_amount': f'{gst_amount:.2f}',
                'sgst_rate': f'{gst_rate:.2f}',
                'sgst_amount': f'{gst_amount:.2f}',
                'total_value': f'{taxable + (gst_amount * 2):.2f}',
                'seller_name': f'Test Supplier {i % 5 + 1}',
                'hsn_code': '998314',
                'itc_eligible': 'true'
            })

generate_test_invoices(100)
print("Generated test_invoices.csv with 100 invoices")
```

---

## 13. **Document Organization** 📁

Recommended folder structure:

```
test-data/
├── invoices/
│   ├── images/
│   │   ├── good-quality/
│   │   │   ├── invoice_001.jpg
│   │   │   ├── invoice_002.png
│   │   │   └── ...
│   │   ├── poor-quality/
│   │   │   ├── blurry_001.jpg
│   │   │   └── ...
│   │   └── pdfs/
│   │       ├── invoice_001.pdf
│   │       └── ...
│   ├── bulk-csv/
│   │   ├── valid/
│   │   │   ├── invoices_jan2024.csv
│   │   │   └── invoices_feb2024.csv
│   │   ├── invalid/
│   │   │   └── invoices_with_errors.csv
│   │   └── large/
│   │       └── invoices_1000_rows.csv
│   └── bulk-excel/
│       └── invoices_bulk.xlsx
├── gstr-data/
│   ├── gstr2a/
│   │   ├── gstr2a_jan2024.json
│   │   ├── gstr2a_jan2024.csv
│   │   └── gstr2a_feb2024.json
│   └── gstr2b/
│       └── gstr2b_jan2024.json
└── reconciliation/
    ├── matched/
    ├── mismatched/
    └── test-scenarios/
```

---

## 14. **Real-World Sample Invoices** 💼

If you have access to real GST invoices (anonymized):
- Use actual invoice formats from Indian vendors
- Ensure they contain all required fields
- Remove/anonymize sensitive information
- Keep variety in layouts (different vendor formats)

---

## Summary Checklist 📝

### Bare Minimum (5 files):
- [ ] 1 clear invoice image (JPG/PNG)
- [ ] 1 CSV with 10-20 invoices
- [ ] 1 GSTR-2A CSV
- [ ] 1 low quality invoice image
- [ ] 1 PDF invoice

### Comprehensive Testing (20+ files):
- [ ] 10+ invoice images (various qualities)
- [ ] 5+ PDF invoices
- [ ] 3+ CSV bulk imports (valid, invalid, large)
- [ ] 2+ XLSX files
- [ ] 3+ GSTR-2A/2B files (different periods)
- [ ] Edge case CSVs (reverse charge, non-ITC, CESS)

### Generated by Scripts:
- [ ] Large CSV (1000 rows)
- [ ] Matching GSTR-2A data for reconciliation testing
- [ ] Various mismatch scenarios

---

**🎯 Priority Order:**
1. Get authentication token (generate fresh JWT)
2. Create at least 1 organization
3. Prepare minimum 5 test files listed above
4. Start with Phase 1-3 testing
5. Progress to reconciliation and reporting

**⚠️ Important**: Your current JWT token has expired. Generate a new one before testing any APIs!

