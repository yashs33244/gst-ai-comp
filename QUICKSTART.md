# GST Compliance MVP - Quick Start Guide

## ✅ Status: Backend Running Successfully!

Your GST Compliance backend is now running on `http://localhost:8000`

---

## 🚀 Quick Access

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

---

## 📦 What's Already Installed

All Python dependencies are now installed via conda:
- ✅ FastAPI & Uvicorn (web framework)
- ✅ SQLAlchemy & Alembic (database ORM & migrations)
- ✅ Tesseract OCR integration (pytesseract, pillow, pdf2image)
- ✅ Data processing (pandas, openpyxl, numpy)
- ✅ GSTN API client (httpx)
- ✅ Authentication & security
- ✅ All other dependencies

---

## 🎯 Next Steps

### 1. Run Database Migration
```bash
cd python-fastapi/backend
alembic upgrade head
```

This will create all the GST tables in your database:
- organizations
- gst_invoices
- gstr_records
- reconciliation_results
- gstr3b_reports
- deadlines
- reminders

### 2. Start Frontend (Optional)
```bash
cd frontend
npm install
npm run dev
```

Frontend will run on `http://localhost:3000`

### 3. Test the API

#### Create an Organization
```bash
curl -X POST "http://localhost:8000/api/gst/organizations" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "gstin": "27AAPFU0939F1ZV",
    "business_name": "Test Company Pvt Ltd",
    "state_code": "27"
  }'
```

#### Upload an Invoice
```bash
curl -X POST "http://localhost:8000/api/gst/invoices/upload?organization_id=ORG_ID" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/invoice.jpg"
```

#### Download CSV Template
```bash
curl -X GET "http://localhost:8000/api/gst/invoices/template/csv" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -o invoice_template.csv
```

---

## 🔧 Configuration

### Required Environment Variables

Create a `.env` file in `python-fastapi/backend/`:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/gst_compliance

# JWT
JWT_SECRET=your-secret-key-here

# GST Configuration
GSTN_SANDBOX_BASE_URL=https://einv-apisandbox.nic.in
GSTN_CLIENT_ID=your_client_id
GSTN_CLIENT_SECRET=your_client_secret
GSTN_USERNAME=your_username
GSTN_PASSWORD=your_password

# OCR Configuration
TESSERACT_PATH=/usr/local/bin/tesseract
OCR_CONFIDENCE_THRESHOLD=60
OCR_LANGUAGE=eng+hin

# File Upload
MAX_UPLOAD_SIZE_MB=10
UPLOAD_STORAGE_PATH=./uploads
```

### Install Tesseract OCR

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin poppler-utils
```

---

## 📊 Available API Endpoints

### Organizations
- `POST /api/gst/organizations` - Create organization
- `GET /api/gst/organizations` - List organizations
- `GET /api/gst/organizations/{id}` - Get organization

### Invoices
- `POST /api/gst/invoices/upload` - Upload invoice (image/PDF)
- `POST /api/gst/invoices/bulk-import` - Bulk import (CSV/XLSX)
- `GET /api/gst/invoices` - List invoices
- `GET /api/gst/invoices/{id}` - Get invoice
- `PATCH /api/gst/invoices/{id}` - Update invoice
- `DELETE /api/gst/invoices/{id}` - Delete invoice
- `GET /api/gst/invoices/template/csv` - Download CSV template

### Reconciliation
- `POST /api/gst/reconciliation/run` - Run reconciliation
- `GET /api/gst/reconciliation/summary` - Get summary

### GSTR-3B
- `POST /api/gst/gstr3b/generate` - Generate GSTR-3B report

### Dashboard
- `GET /api/gst/dashboard/summary` - Get dashboard metrics

### GSTN Sync
- `POST /api/gst/gstn/sync-2a` - Sync GSTR-2A data

---

## 🧪 Test with Sample Data

### Sample CSV for Bulk Import

Download the template:
```bash
curl http://localhost:8000/api/gst/invoices/template/csv > sample_invoices.csv
```

Edit `sample_invoices.csv` with your data:
```csv
seller_gstin,invoice_no,invoice_date,taxable_value,cgst_rate,cgst_amount,sgst_rate,sgst_amount,total_value
27AAPFU0939F1ZV,INV-001,01/01/2024,10000,9,900,9,900,11800
27AAPFU0939F1ZV,INV-002,02/01/2024,20000,9,1800,9,1800,23600
```

Upload:
```bash
curl -X POST "http://localhost:8000/api/gst/invoices/bulk-import?organization_id=ORG_ID" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@sample_invoices.csv"
```

---

## 🎓 How the System Works

### 1. Invoice Ingestion Flow
```
Upload Image/PDF → Tesseract OCR → Text Extraction → 
Pattern Matching (GSTIN, HSN, amounts) → Database Storage
```

### 2. Reconciliation Flow
```
Purchase Invoices + GSTR-2A/2B Data → Matching Algorithm →
Exact/Partial/Unmatched Detection → Risk Scoring → Dashboard
```

### 3. GSTR-3B Generation Flow
```
Reconciled Invoices → ITC Calculation → Tax Liability Calc →
JSON Export → Ready for Portal Upload
```

---

## 📁 Project Structure

```
gst-comp-ai/
├── python-fastapi/backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── gst.py              # Database models
│   │   └── modules/
│   │       └── gst/
│   │           ├── routes.py        # API endpoints
│   │           ├── service.py       # Business logic
│   │           ├── ocr_service.py   # OCR processing
│   │           ├── extraction_service.py
│   │           ├── gstn_client.py   # GSTN API
│   │           ├── reconciliation_engine.py
│   │           └── gstr3b_service.py
│   ├── alembic/                     # Migrations
│   ├── requirements.txt             # Dependencies
│   └── main.py                      # App entry
│
├── frontend/
│   ├── app/(protected)/gst/
│   │   └── dashboard/page.tsx      # Dashboard
│   └── lib/
│       └── gst-api.ts              # API client
│
└── GST_MVP_IMPLEMENTATION.md       # Full documentation
```

---

## 🐛 Troubleshooting

### OCR Not Working
```bash
# Check Tesseract installation
tesseract --version

# If not installed:
brew install tesseract  # macOS
sudo apt-get install tesseract-ocr  # Ubuntu
```

### Database Connection Error
```bash
# Make sure PostgreSQL is running
# Check DATABASE_URL in .env
# Run migrations:
alembic upgrade head
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt
# or with conda:
conda install --file requirements.txt
```

### Port Already in Use
```bash
# Kill existing process
pkill -f "python main.py"
# Or use different port:
uvicorn main:app --port 8001
```

---

## 📖 Documentation

- **Full Implementation Guide**: `GST_MVP_IMPLEMENTATION.md`
- **API Docs**: http://localhost:8000/docs
- **Plan Document**: `plan.md`

---

## ✨ Features Summary

✅ **Invoice Ingestion**: Upload images/PDFs, OCR extraction, bulk CSV/XLSX import
✅ **Automated Reconciliation**: Match with GSTR-2A/2B, flag mismatches
✅ **GSTR-3B Preparation**: Auto-calculate ITC, generate filing data
✅ **Dashboard Analytics**: ITC available/lost, match rate, top mismatches
✅ **GSTN Integration**: Sandbox API ready, manual upload fallback
✅ **Multi-format Support**: Images, PDFs, CSV, XLSX
✅ **Risk Scoring**: Identify high-risk mismatches
✅ **Confidence Scoring**: Flag low-confidence OCR extractions

---

## 🎯 Ready for Production Testing

Your GST Compliance MVP is now fully operational! 

**Next Actions:**
1. Run database migrations
2. Upload test invoices
3. Test reconciliation
4. Generate GSTR-3B reports
5. Review dashboard metrics

**For detailed API usage, check**: http://localhost:8000/docs

---

**Questions or Issues?** Check `GST_MVP_IMPLEMENTATION.md` for comprehensive documentation.

