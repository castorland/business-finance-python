# Database Enhancement Summary

## 🎉 What's Been Added

Your Business Finance Tracker has been enhanced with **full database support**! You can now store data persistently and manually edit, add, or delete any entry.

## 📦 New Files Added

1. **models.py** - Database models (tables structure)
2. **database.py** - Database operations and repositories
3. **migrate_to_db.py** - Script to import PDF data into database
4. **DATABASE_GUIDE.md** - Comprehensive database documentation
5. **QUICK_REFERENCE.md** - Quick command reference
6. **DATABASE_ENHANCEMENT.md** - This file

## 🔄 Modified Files

1. **app.py** - Updated to use database + added CRUD API endpoints
2. **requirements.txt** - Added SQLAlchemy and Flask-SQLAlchemy
3. **README.md** - Updated with database features

## 🚀 How to Get Started

### Step 1: Install New Dependencies

```bash
cd "/Users/hgabor/Projektek/Business finance"
pip install -r requirements.txt
```

This installs:
- SQLAlchemy 2.0.23
- Flask-SQLAlchemy 3.1.1

### Step 2: Run Migration (First Time Only)

```bash
python3 migrate_to_db.py
```

This interactive script will:
1. Ask if you want SQLite (recommended) or PostgreSQL
2. Ask which years to migrate (2024, 2025, or both)
3. Extract all data from your PDFs
4. Store in database
5. Show verification summary

**Recommended:** Choose SQLite (option 1) and migrate both years (option 3).

### Step 3: Start the Application

```bash
./start.sh
```

Or:

```bash
python3 app.py
```

Open browser: **http://localhost:5001**

## ✨ New Features

### 1. Persistent Storage
- Data stored in `finance.db` (SQLite) or PostgreSQL
- No need to re-parse PDFs every time
- Much faster startup

### 2. Manual Editing via REST API
- **Create** new entries
- **Read** existing data
- **Update** any field
- **Delete** entries

### 3. Data Source Tracking
Every entry knows its source:
- `pdf_extracted` - From PDF, can be updated on reload
- `manual_entry` - Manually created, protected from reload
- `manual_edited` - Was from PDF but you edited it, protected

### 4. Smart Reload
Click "🔄 Reload Data" to re-extract from PDFs:
- Updates PDF-extracted entries
- **Preserves** your manual edits
- Adds new entries found
- Never overwrites manual changes

### 5. Audit Trail
- `created_at` - When entry was created
- `updated_at` - When last modified
- `verified` - Flag for reviewed entries
- `notes` - Your comments

### 6. Extraction Logs
Track every PDF extraction run with counts and errors.

## 📊 Database Structure

### Tables Created

1. **invoices** - Your issued invoices
   - invoice_number, date, client, amounts, VAT rate
   - data_source, verified, notes, timestamps

2. **nav_obligations** - Monthly tax obligations
   - year, month, ÁFA, TB, SZOCHO, SZJA, total
   - has_arrears, deadline, notes

3. **bank_payments** - Payments to NAV
   - year, month, date, payment_type, amount
   - description, transaction_id, notes

4. **extraction_logs** - PDF extraction history
   - extraction_date, year, counts, status, errors

## 🔧 API Endpoints

### Invoices
- `GET /api/invoices` - List all invoices
- `GET /api/invoices?year=2024` - Filter by year
- `GET /api/invoices?year=2024&month=3` - Filter by year+month
- `GET /api/invoices/123` - Get single invoice
- `POST /api/invoices` - Create new invoice
- `PUT /api/invoices/123` - Update invoice
- `DELETE /api/invoices/123` - Delete invoice

### NAV Obligations
- `GET /api/obligations` - List all obligations
- `GET /api/obligations?year=2024` - Filter by year
- `GET /api/obligations/12` - Get single obligation
- `POST /api/obligations` - Create new obligation
- `PUT /api/obligations/12` - Update obligation
- `DELETE /api/obligations/12` - Delete obligation

### Bank Payments
- `GET /api/payments` - List all payments
- `GET /api/payments?year=2024&month=3` - Filter
- `GET /api/payments/456` - Get single payment
- `POST /api/payments` - Create new payment
- `PUT /api/payments/456` - Update payment
- `DELETE /api/payments/456` - Delete payment

### Other
- `GET /api/reload` - Re-extract from PDFs
- `GET /api/stats` - Statistics
- `GET /api/extraction-logs` - View extraction history
- `GET /api/summary/<year>` - Monthly summary (existing)
- `GET /api/running/<year>` - Running totals (existing)
- `GET /api/details/<year>/<month>` - Month details (existing)

## 💻 Usage Examples

### View Data
```bash
# In browser
http://localhost:5001

# Via API
curl http://localhost:5001/api/invoices?year=2024

# In SQLite
sqlite3 finance.db
SELECT * FROM invoices WHERE year='2024';
.quit
```

### Edit Invoice
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"gross_amount": 127000, "notes": "Corrected amount"}'
```

### Add New Invoice
```bash
curl -X POST http://localhost:5001/api/invoices \
  -H "Content-Type: application/json" \
  -d '{
    "invoice_number": "E-HG-2025-050",
    "year": "2025",
    "month": 3,
    "date": "2025-03-15",
    "client": "Test Client",
    "net_amount": 100000,
    "vat_amount": 27000,
    "gross_amount": 127000,
    "vat_rate": 27
  }'
```

### Delete Entry
```bash
curl -X DELETE http://localhost:5001/api/invoices/123
```

### Reload from PDFs
```bash
# In browser: Click "🔄 Reload Data" button
# Or via API:
curl http://localhost:5001/api/reload
```

## 🔒 Data Protection

Your manual edits are **protected**:

1. **Scenario:** You extract data from PDFs → entries marked `pdf_extracted`
2. **Scenario:** You edit an invoice → marked `manual_edited`
3. **Scenario:** You reload from PDFs → your edit is preserved!
4. **Scenario:** You add new invoice manually → marked `manual_entry`, never touched by reload

## 📦 Backup & Restore

### SQLite (Default)
```bash
# Backup
cp finance.db finance_backup_$(date +%Y%m%d).db

# Restore
cp finance_backup_20250115.db finance.db
```

### PostgreSQL
```bash
# Backup
pg_dump -U finance_user finance > backup.sql

# Restore
psql -U finance_user finance < backup.sql
```

## 🔄 Migration Process Explained

When you run `python3 migrate_to_db.py`:

1. **Initialization**
   - Creates database tables
   - Connects to SQLite or PostgreSQL

2. **Extraction**
   - Reads all PDFs from Invoices/, NAV/, CIB/ folders
   - Uses existing `extractor.py` logic

3. **Import**
   - Inserts invoices (checks for duplicates by invoice_number)
   - Inserts obligations (checks by year+month)
   - Inserts payments (checks by transaction_id if available)
   - Marks all as `pdf_extracted`

4. **Logging**
   - Creates extraction log with counts and errors

5. **Verification**
   - Shows summary of what was imported
   - Displays monthly breakdown

## 🆚 Comparison: Before vs After

### Before (PDF-only)
- ❌ Re-parse PDFs every startup (slow)
- ❌ No way to fix extraction errors
- ❌ No manual entry capability
- ❌ No history tracking
- ❌ Data lost on restart

### After (Database)
- ✅ Fast database loading
- ✅ Full CRUD operations
- ✅ Manual editing via API
- ✅ Audit trail (created_at, updated_at)
- ✅ Persistent storage
- ✅ Data source tracking
- ✅ Protected manual edits
- ✅ Extraction logs

## 📚 Documentation Files

1. **README.md** - Main documentation, quick start
2. **DATABASE_GUIDE.md** - Detailed database documentation (518 lines!)
   - Complete CRUD API examples
   - PostgreSQL setup guide
   - Troubleshooting
   - Best practices

3. **QUICK_REFERENCE.md** - Command cheat sheet
   - Common operations
   - SQL queries
   - API examples

4. **DATABASE_ENHANCEMENT.md** - This file
   - What's new
   - How to migrate
   - Overview

5. **PROJECT_SUMMARY.md** - Original project documentation

## 🎯 What You Can Do Now

### 1. Fix Extraction Errors
If a PDF was parsed incorrectly:
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"net_amount": 100000, "notes": "Corrected from PDF error"}'
```

### 2. Add Missing Entries
If something wasn't in a PDF:
```bash
curl -X POST http://localhost:5001/api/obligations \
  -H "Content-Type: application/json" \
  -d '{"year": "2025", "month": 3, "afa": 300000, "tb": 50000, ...}'
```

### 3. Delete Duplicates
If extraction created duplicates:
```bash
curl -X DELETE http://localhost:5001/api/invoices/456
```

### 4. Add Notes
Document your changes:
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"notes": "Confirmed with client via email on 2025-01-15"}'
```

### 5. Mark as Verified
Flag entries you've checked:
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"verified": true}'
```

### 6. Query the Database
```bash
sqlite3 finance.db

-- Total income 2024
SELECT SUM(gross_amount) FROM invoices WHERE year='2024';

-- Monthly obligations
SELECT month, afa, tb, szocho, szja, total 
FROM nav_obligations WHERE year='2024' ORDER BY month;

-- Find unverified entries
SELECT * FROM invoices WHERE verified=0;
```

## 🔮 Future Enhancements (Ideas)

Could be added later:
- 🎨 Web-based editor UI (no need for curl)
- 📊 Enhanced charts and graphs
- 📧 Email reminders for deadlines
- 📱 Mobile app
- 🔍 Advanced search/filtering
- 📤 Excel/CSV export
- 👥 Multi-user support (with PostgreSQL)
- 🔐 User authentication

## ⚠️ Important Notes

1. **First time:** You MUST run `python3 migrate_to_db.py` before starting the app
2. **Database file:** `finance.db` is created in the project directory
3. **Backup recommended:** Before major changes, backup the database
4. **Manual edits protected:** Reload won't overwrite your changes
5. **Web UI:** Current version shows data, editing via API (web editor coming)

## 🐛 Troubleshooting

### "Database not initialized"
```bash
python3 migrate_to_db.py
```

### Migration errors
- Check PDF files exist
- Check file permissions
- Read error messages in output
- Fix source files and re-run

### Can't see new data
- Click "🔄 Reload Data" in browser
- Or: `curl http://localhost:5001/api/reload`

### Want to start fresh
```bash
rm finance.db
python3 migrate_to_db.py
```

## 📊 Example Workflow

### Morning Routine
```bash
# 1. Start the app
./start.sh

# 2. Open browser
open http://localhost:5001

# 3. Check your finances
# View dashboard, running totals, monthly breakdown
```

### When New Invoices Arrive
```bash
# 1. Save PDFs to Invoices/2025/
# 2. Reload data
curl http://localhost:5001/api/reload

# 3. Verify in browser
# Check that new invoices appear
```

### When Fixing Errors
```bash
# 1. Find the entry ID
curl http://localhost:5001/api/invoices?year=2025&month=3

# 2. Update it
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"gross_amount": 127000, "verified": true, "notes": "Fixed"}'

# 3. Verify in browser
# Check the change appears in dashboard
```

### Monthly Backup
```bash
# Create backup
cp finance.db "backups/finance_$(date +%Y%m%d).db"
```

## 🎓 Learning SQL

Want to explore your data directly?

```bash
sqlite3 finance.db

-- List tables
.tables

-- Show table structure
.schema invoices

-- Count entries
SELECT COUNT(*) FROM invoices;

-- Sum by year
SELECT year, SUM(gross_amount) as total FROM invoices GROUP BY year;

-- Find specific invoice
SELECT * FROM invoices WHERE invoice_number='E-HG-2024-001';

-- Exit
.quit
```

## 📝 Summary

You now have:
- ✅ Database storage (SQLite by default)
- ✅ Full CRUD API
- ✅ Manual editing capability
- ✅ Data source tracking
- ✅ Protected manual edits
- ✅ Extraction logs
- ✅ Fast performance
- ✅ Easy backup/restore

Your data is:
- 💾 Stored persistently
- ✏️ Editable and correctable
- 🔒 Protected from accidental overwrites
- 📊 Queryable via SQL
- 🔄 Updateable from PDFs
- 🕐 Timestamped and tracked

**Next Steps:**
1. Run `python3 migrate_to_db.py`
2. Start using the app
3. Try editing some entries
4. Set up regular backups

Enjoy your enhanced Business Finance Tracker! 🚀

---

**Created:** January 2025
**Database Support Added By:** Claude (AI Assistant)
**For:** Gábor Hódos - Hungarian Solo Entrepreneur