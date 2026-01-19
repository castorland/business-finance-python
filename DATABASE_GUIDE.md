# Database Enhancement Guide

## Overview

The Business Finance Tracker has been enhanced with **database support** (SQLite/PostgreSQL). This allows you to:

✅ **Persistent storage** - Data is saved permanently, no need to re-parse PDFs every time
✅ **Manual editing** - Fix extraction errors, add missing entries, or update incorrect data
✅ **Data integrity** - Track which entries are from PDFs vs. manually entered
✅ **Performance** - Much faster loading after initial import
✅ **Audit trail** - See when data was created/modified

## What Changed?

### Before (PDF-only version):
- Data extracted from PDFs on every startup
- No way to edit or fix extraction errors
- Slow on large document sets
- No history tracking

### After (Database version):
- Data stored in database (SQLite by default)
- CRUD API for manual editing
- Fast loading from database
- Track data source (PDF vs. manual)
- Extraction logs

## Getting Started

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- SQLAlchemy (database ORM)
- Flask-SQLAlchemy (Flask integration)

### Step 2: Run Migration

Import your existing PDF data into the database:

```bash
python3 migrate_to_db.py
```

This interactive script will:
1. Ask which database type you want (SQLite or PostgreSQL)
2. Ask which years to migrate (2024, 2025, or both)
3. Extract data from your PDFs
4. Import into database
5. Show verification summary

**Default choice (recommended):** SQLite - no setup needed, just works!

### Step 3: Start the Application

```bash
./start.sh
```

Or manually:

```bash
python3 app.py
```

The app will now load data from the database instead of re-parsing PDFs.

## Database Structure

### Tables

#### 1. **invoices**
Stores all your issued invoices.

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| invoice_number | String | Unique invoice number (e.g., E-HG-2024-001) |
| year | String | Year (e.g., "2024") |
| month | Integer | Month number (1-12) |
| date | String | Invoice date (YYYY-MM-DD) |
| client | String | Client name |
| net_amount | Float | Net amount in HUF |
| vat_amount | Float | VAT amount in HUF |
| gross_amount | Float | Gross amount in HUF |
| vat_rate | Integer | VAT percentage (e.g., 27) |
| data_source | Enum | pdf_extracted, manual_entry, or manual_edited |
| verified | Boolean | Has this been manually verified? |
| notes | Text | Your notes |
| created_at | DateTime | When created |
| updated_at | DateTime | When last updated |

#### 2. **nav_obligations**
Stores monthly tax obligations.

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| year | String | Year (e.g., "2024") |
| month | Integer | Month number (1-12) |
| deadline | String | Payment deadline (YYYY-MM-DD) |
| afa | Float | ÁFA (VAT) amount |
| tb | Float | TB-járulék (Health insurance) |
| szocho | Float | SZOCHO (Social contribution) |
| szja | Float | SZJA (Income tax) |
| total | Float | Total obligations |
| has_arrears | Boolean | Does month have arrears? |
| arrears_note | Text | Note about arrears |
| data_source | Enum | Source of data |
| verified | Boolean | Verified flag |
| notes | Text | Your notes |
| created_at | DateTime | When created |
| updated_at | DateTime | When last updated |

#### 3. **bank_payments**
Stores payments made to NAV.

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| year | String | Year |
| month | Integer | Month number |
| date | String | Payment date |
| payment_type | String | afa, tb, szocho, szja, or other_nav |
| amount | Float | Payment amount in HUF |
| description | Text | Payment description |
| transaction_id | String | Bank transaction ID |
| data_source | Enum | Source of data |
| verified | Boolean | Verified flag |
| notes | Text | Your notes |
| created_at | DateTime | When created |
| updated_at | DateTime | When last updated |

#### 4. **extraction_logs**
Tracks PDF extraction runs.

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| extraction_date | DateTime | When extraction ran |
| year | String | Year processed |
| invoices_extracted | Integer | Count of invoices |
| obligations_extracted | Integer | Count of obligations |
| payments_extracted | Integer | Count of payments |
| status | String | success, partial, or failed |
| errors | Text | Error messages if any |

## Using the Database

### Viewing Data

**Web Interface:**
- Go to http://localhost:5001
- Same dashboard as before, but now loads from database

**Direct SQL (SQLite):**
```bash
sqlite3 finance.db

# View all invoices for 2024
SELECT * FROM invoices WHERE year = '2024';

# View obligations by month
SELECT month, afa, tb, szocho, szja, total 
FROM nav_obligations 
WHERE year = '2024' 
ORDER BY month;

# Count manual entries
SELECT data_source, COUNT(*) 
FROM invoices 
GROUP BY data_source;
```

### Manual Editing via API

The application now provides REST API endpoints for CRUD operations.

#### **Invoices**

**Get all invoices:**
```bash
curl http://localhost:5001/api/invoices
curl http://localhost:5001/api/invoices?year=2024
curl http://localhost:5001/api/invoices?year=2024&month=3
```

**Get single invoice:**
```bash
curl http://localhost:5001/api/invoices/123
```

**Create new invoice:**
```bash
curl -X POST http://localhost:5001/api/invoices \
  -H "Content-Type: application/json" \
  -d '{
    "invoice_number": "E-HG-2025-999",
    "year": "2025",
    "month": 3,
    "date": "2025-03-15",
    "client": "Test Client",
    "net_amount": 100000,
    "vat_amount": 27000,
    "gross_amount": 127000,
    "vat_rate": 27,
    "notes": "Manually added invoice"
  }'
```

**Update invoice:**
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{
    "net_amount": 110000,
    "vat_amount": 29700,
    "gross_amount": 139700,
    "notes": "Corrected amount"
  }'
```

**Delete invoice:**
```bash
curl -X DELETE http://localhost:5001/api/invoices/123
```

#### **NAV Obligations**

**Get all obligations:**
```bash
curl http://localhost:5001/api/obligations?year=2024
```

**Create new obligation:**
```bash
curl -X POST http://localhost:5001/api/obligations \
  -H "Content-Type: application/json" \
  -d '{
    "year": "2025",
    "month": 3,
    "afa": 300000,
    "tb": 50000,
    "szocho": 40000,
    "szja": 0,
    "total": 390000,
    "notes": "Manually entered"
  }'
```

**Update obligation:**
```bash
curl -X PUT http://localhost:5001/api/obligations/12 \
  -H "Content-Type: application/json" \
  -d '{
    "afa": 320000,
    "total": 410000,
    "notes": "Corrected ÁFA amount"
  }'
```

**Delete obligation:**
```bash
curl -X DELETE http://localhost:5001/api/obligations/12
```

#### **Bank Payments**

**Get all payments:**
```bash
curl http://localhost:5001/api/payments?year=2024&month=3
```

**Create new payment:**
```bash
curl -X POST http://localhost:5001/api/payments \
  -H "Content-Type: application/json" \
  -d '{
    "year": "2025",
    "month": 3,
    "date": "2025-03-20",
    "payment_type": "afa",
    "amount": 300000,
    "description": "ÁFA payment for February",
    "notes": "Manually recorded"
  }'
```

**Update payment:**
```bash
curl -X PUT http://localhost:5001/api/payments/456 \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 310000,
    "notes": "Corrected amount"
  }'
```

**Delete payment:**
```bash
curl -X DELETE http://localhost:5001/api/payments/456
```

### Reloading from PDFs

If you add new PDFs or want to update from source documents:

**Via Web Interface:**
- Click the "🔄 Reload Data" button

**Via API:**
```bash
curl http://localhost:5001/api/reload
```

This will:
- Re-extract data from all PDFs
- Update PDF-extracted entries in database
- **NOT overwrite** manually edited entries
- Add any new entries found

### Data Source Tracking

Every entry tracks its source:

- **pdf_extracted** - Extracted from PDF, can be updated by reload
- **manual_entry** - Manually created, won't be touched by reload
- **manual_edited** - Was from PDF but manually edited, protected from reload

This ensures your manual corrections are never lost!

## Switching to PostgreSQL

If you need more power (multiple users, better performance, etc.):

### Step 1: Install PostgreSQL

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux:**
```bash
sudo apt-get install postgresql
sudo systemctl start postgresql
```

### Step 2: Create Database

```bash
psql postgres
CREATE DATABASE finance;
CREATE USER finance_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE finance TO finance_user;
\q
```

### Step 3: Run Migration with PostgreSQL

```bash
python3 migrate_to_db.py
# Choose option 2 (PostgreSQL)
# Enter connection details
```

### Step 4: Update app.py

Change the database URL in `app.py`:

```python
# Replace this:
db_url = f"sqlite:///{db_path}"

# With this:
db_url = "postgresql://finance_user:your_password@localhost:5432/finance"
```

## Backup and Restore

### SQLite Backup

**Backup:**
```bash
cp finance.db finance_backup_$(date +%Y%m%d).db
```

**Restore:**
```bash
cp finance_backup_20250115.db finance.db
```

### PostgreSQL Backup

**Backup:**
```bash
pg_dump -U finance_user finance > finance_backup_$(date +%Y%m%d).sql
```

**Restore:**
```bash
psql -U finance_user finance < finance_backup_20250115.sql
```

## Troubleshooting

### Database not found error

**Problem:** `Database not initialized!`

**Solution:**
```bash
python3 migrate_to_db.py
```

### Can't edit data in web interface

**Status:** Web UI for editing is coming in the next version. For now, use:
- Direct SQL queries (SQLite)
- REST API calls (curl commands above)
- Or request a web-based editor

### Migration errors

**Problem:** Extraction errors during migration

**Solution:**
1. Check the error messages
2. Common issues:
   - Missing PDF files
   - Corrupted PDFs
   - Inconsistent naming
3. Fix the source files and re-run migration

### Want to start fresh

**Reset database:**
```bash
# SQLite
rm finance.db
python3 migrate_to_db.py

# PostgreSQL
psql -U finance_user finance
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
\q
python3 migrate_to_db.py
```

## Best Practices

### 1. Regular Backups
```bash
# Add to cron for daily backups
0 2 * * * cp /path/to/finance.db /path/to/backups/finance_$(date +\%Y\%m\%d).db
```

### 2. Verify Data After Migration
```bash
python3 migrate_to_db.py
# Check the verification output carefully
```

### 3. Mark Verified Entries
When you manually check an entry:
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"verified": true}'
```

### 4. Use Notes Field
Add context to your edits:
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"notes": "Client confirmed this amount via email 2025-01-15"}'
```

## Next Steps

### Upcoming Features
- 🎨 Web-based editor UI (no need for curl commands)
- 📊 Enhanced charts and reports
- 📧 Email reminders for upcoming payments
- 📱 Mobile-friendly interface
- 🔍 Advanced search and filtering

### Contribute
This is your tool! Feel free to:
- Add features you need
- Improve the database schema
- Create new reports
- Share feedback

## Summary

You now have:
✅ Persistent database storage
✅ Full CRUD operations via API
✅ Data source tracking
✅ Manual editing capability
✅ Protection for manual entries
✅ Extraction logs and audit trail

Your financial data is now:
- Stored permanently
- Editable and correctable
- Fast to access
- Well-organized
- Backed up easily

Enjoy your enhanced Business Finance Tracker! 🎉