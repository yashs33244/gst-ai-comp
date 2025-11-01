---

# A — Market signals & pain points (brief, cited)

* India’s MSME base is huge (commonly cited ≈ 63M+ units; some reports show >73M by Sept 2024 depending on source). This is the addressable market that needs simple GST tools. ([ET Edge Insights][1])
* Existing vendors (ClearTax, Tally, etc.) offer reconciliation, e-invoicing and ERP connectors and tout AI/matching — but they target enterprises / accountants and are perceived as complex/pricey for small kirana / shop owners. This leaves a gap for a low-friction, chat/WhatsApp-first product. ([ClearTax][2])
* Big ongoing pain points: mismatches between GSTR-2A/2B and books (supplier delays or wrong invoices), ITC denials, and new stricter filing rules that reduce editability of GSTR-3B (meaning buyers need cleaner upstream data). These make automated reconciliation and supplier nudges extremely valuable. ([TaxTMI][3])

---

# B — Prioritized feature set (MVP → v1 → v2)

## MVP (must-have; what gets you to first paying users)

1. **Invoice ingestion**

   * Upload photo / forward invoice via WhatsApp / mobile app / bulk CSV/XLSX import.
   * OCR + structured extraction: seller GSTIN, invoice no/date, HSN, taxable value, tax rates, ITC tags.
2. **Automated reconciliation**

   * Match purchase invoices with GSTR-2A/2B (auto-pull GSTN-populated data or let users upload GSTN extracts).
   * Flag unmatched invoices and categorize (missing seller file, wrong GSTIN, amount mismatch, tax rate mismatch).
3. **GSTR-3B prep + one-click filing export**

   * Prepare GSTR-3B summary, downloadable JSON/CSV or file for CA/portal.
   * (Optional early integration with e-filing via partner APIs when certified).
4. **Deadline & reminder engine**

   * Calendar, WhatsApp/SMS reminders, overdue risk scoring.
5. **Simple dashboard**

   * Pending ITC, potential ITC lost, reconciliation status, top 5 mismatches.
6. **Language support**

   * English + Hindi + 2 regional languages for the target pilot geography.

## v1 (paying features; next 3–6 months)

7. **Smart matching rules & fuzzy matching**

   * 1:many and many:many matching, custom thresholds, learn from manual corrections.
8. **ITC optimization suggestions**

   * Show recoverable ITC and how to recover (contact seller, raise dispute).
9. **Supplier outreach workflows**

   * Auto emails/WhatsApp templates to suppliers with links to upload missing invoices.
10. **CA/Accountant collaboration mode**

* Share client workspace, approvals, audit trail, role-based access.

11. **Secure storage & retention**

* Retain invoices 6+ years, exportable archive.

## v2+ (scale & differentiation)

12. **Auto-filing (GSTN certified integration)**
13. **E-invoice & e-waybill generation**
14. **Bank & accounting sync (Tally/Xero/Zoho/QuickBooks)**
15. **Predictive risk scoring (penalty likelihood, cashflow impact)**
16. **Market segmentation & add-ons (payroll, inventory)**

---

# C — System design (high level)

## Core components (microservices recommended)

1. **API Gateway / Auth**

   * JWT + role access (owner, CA, staff).
2. **Ingestion Service**

   * Accepts images, PDFs, CSVs, WhatsApp attachments (webhook). Preprocess (deskew, crop).
3. **OCR & Extraction**

   * OCR engine (open-source + ML fine tuning) → NER models to extract structured fields.
   * Post-OCR sanitization rules (GSTIN regex, HSN validation).
4. **Reconciliation Engine**

   * Rules engine: exact match → fuzzy match → manual review queue.
   * Matching index using hashed keys (GSTIN+invoice no+amount+date) and similarity scoring.
5. **GSTN / External Data Connector**

   * Connector to fetch GSTR-2A/2B/GSTN data (or accept user-uploaded GSTN replies).
6. **Return Preparation Module**

   * Build GSTR-1/GSTR-3B payloads, validation rules, compliance checks.
7. **Workflow & Notifications**

   * Reminders, supplier outreach workflows, SLA management.
8. **User UI / Dashboard**

   * Web app + lightweight mobile web view + WhatsApp bot interface.
9. **Admin / CA Portal**

   * Bulk actions, audit logs, approvals.
10. **Data Lake / Storage**

* Store raw docs + parsed JSON + backups (encryption at rest).

11. **ML Ops & Model Store**

* Re-training pipeline for OCR/NER and matching model improvements.

## Data flow (simple)

User uploads invoice → Ingestion → OCR/NER → Parsed invoice saved → Reconciliation engine attempts match with GSTR-2A/2B (via GSTN connector or uploaded data) → If matched, move to verified; if not, flag & push to manual review → After review, include in GSTR-3B prep → user/CA reviews → export or e-file.

## Tech stack suggestions

* Backend: Node.js / FastAPI (Python) microservices
* OCR: Google Vision API / AWS Textract (if budget) or Tesseract + custom ML for GST specifics
* ML: Transformers / spaCy for NER, LightGBM for fuzzy matching scoring
* DB: PostgreSQL for transactional + Elasticsearch for fast matching/search
* Storage: S3-compatible object store for PDFs/images
* Queue: RabbitMQ / Kafka for ingestion pipeline
* Frontend: React + Tailwind; WhatsApp integration via Twilio/Meta Business API
* Hosting: AWS / GCP; K8s for scale
* Security: AES-256 at rest, TLS in transit, role-based access, SOC2-like controls for trust

---

# D — Functional requirements (user stories + acceptance criteria)

### 1) Invoice ingestion (owner)

* As a shop owner, I can forward an invoice image on WhatsApp and it gets parsed into a structured invoice within 2–5 minutes.
* Accepts JPG/PNG/PDF/CSV; parsed fields: Supplier name, Supplier GSTIN, Invoice no, Date, Taxable value, IGST/CGST/SGST amounts, HSN, total value.
* Acceptance: >95% extraction accuracy for mandatory fields on sample of 500 invoices after 2 retrain cycles.

### 2) Reconciliation (owner/accountant)

* As a user, I can see which purchase invoices are matched to GSTR-2A/2B and why unmatched items exist (missing supplier file, amount mismatch).
* Acceptance: Matches classified with reason codes; user can resolve or escalate to supplier. Dashboard shows counts.

### 3) GSTR-3B prep & export (owner/CA)

* As a business owner, I can download the prepared GSTR-3B JSON/CSV & a one-page summary for payment.
* Acceptance: GSTR-3B summary lines match aggregated invoices and totals reconcile with books.

### 4) Supplier outreach (owner)

* As a user, I can trigger an automated WhatsApp message to suppliers requesting invoice upload; the system records delivery & responses.
* Acceptance: Tracks delivery status and marks supplier as notified.

### 5) Audit & logs (CA)

* All changes have audit trail: who changed it, timestamp, old/new value.
* Acceptance: Immutable logs retained for 6+ years.

---

# E — UX: Agents (conversational) vs. Document-based dashboard — what customers want

From market signals and typical MSME behaviour:

* **Kirana/shop owners prefer low-effort channels**: WhatsApp + simple mobile UI > full web portal. They want to "send a photo and get it sorted." (high priority)
* **Accountants & mid-sized businesses want dashboards, reports, advanced filters, bulk uploads and CA collaboration**. (secondary)
* **Recommendation**: Hybrid model (WhatsApp-first + Dashboard for power users / CAs).

  * WhatsApp agent handles ingestion, reminders, “What’s my pending ITC?” conversational queries.
  * Dashboard lists documents with status, filters, reconciliation tabs and approvals for CAs.
* **Document vs listing**: users want both — a searchable document listing (invoices with status) and a summarized dashboard + “action cards” (e.g., “5 invoices missing from suppliers — send reminder”). Make documents actionable rather than passive.
  (Design choice justified by UX patterns & competitor products focusing on both ingestion and dashboard.) ([ClearTax][2])

---

# F — Business model, MVP metrics & GTM

## Pricing & packaging (suggested)

* **Freemium**: up to 30 invoices / month free (basic OCR + dashboard), email reminders.
* **Small plan**: ₹299–499 / month — up to 300 invoices + WhatsApp reminders + basic reconciliation.
* **Growth plan**: ₹999–1999 / month — unlimited invoices, CA portal, advanced matching & supplier outreach.
* **Enterprise / CA firm**: custom pricing + integration + SLA.

(This range is positioned under typical CA monthly fees and below heavy enterprise tools.)

## MVP metrics to track (first 6 months)

* Activation: % users who ingest >= 1 invoice in first 7 days.
* Time-to-reconcile: median time from ingestion → reconciled (goal: <24 hrs for simple matches).
* ITC recovered per user (monetary value saved).
* Churn: monthly churn %.
* Conversion rate freemium→paid.
* Supplier response rate to automated outreach.

## GTM channels

* Partnerships with local CA networks (they bring clusters of SMBs).
* WhatsApp-first campaign: run street-level onboarding (physical posters with a number to send invoices).
* Integrations / reseller with billing software vendors & POS providers.

---

# G — Risks & compliance considerations (short)

* **GSTN / e-filing integration**: must comply with GSTN authentication & policies; initially provide export that CAs can upload rather than auto-file to avoid certification delays. (safer MVP path) ([ClearTax][2])
* **Data privacy**: invoices contain financials and GSTINs — build strong encryption, secure retention and clear privacy policy.
* **False positives in reconciliation**: provide manual override + audit trail to avoid wrongful tax claims.

---

# Quick recommended MVP roadmap (12 weeks)

Week 0–2: Core infra + WhatsApp ingestion webhook + basic OCR prototype (Tesseract or Vision API).
Week 3–6: Parsing + storage + simple reconciliation rules + dashboard with pending/in-review views.
Week 7–9: Notifications, supplier outreach templates, CA share link.
Week 10–12: Pilot with 50 small businesses + 5 CA partners; collect feedback, retrain models.
After pilot: Add advanced fuzzy matching, ITC insights, and paid billing.

---

# Final checklist & immediate next steps you can do right now

1. Choose WhatsApp partner (Meta Business API or Twilio) and test upload flow.
2. Build a small dataset (500 real invoices) to fine-tune OCR/NER — that improves extraction quickly.
3. Pilot with 5 micro businesses + 1 CA and implement the reconciliation review loop.
4. Track the ITC recovered metric — that will be your strongest ROI story for sales.

---

[1]: https://etedge-insights.com/featured-insights/indian-msmes-a-decade-of-resilient-growth-and-innovation/?utm_source=chatgpt.com "Indian MSMEs: A decade of resilient growth and innovation"
[2]: https://cleartax.in/gst?utm_source=chatgpt.com "Best GST Software in India for Return Filing, Billing & ..."
[3]: https://www.taxtmi.com/article/detailed?id=13123&utm_source=chatgpt.com "Common Issues in GSTR 2A and How to Resolve Them"
