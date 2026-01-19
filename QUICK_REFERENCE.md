# Quick Reference - Database Edition

## Initial Setup (First Time Only)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Migrate PDF data to database
python3 migrate_to_db.py

# 3. Start the app
./start.sh
```

## Daily Usage

```bash
# Start the application
./start.sh

# Open browser
# http://localhost:5001
```

## Common Operations

### View Data in Browser
```
http://localhost:5001              # Dashboard
http://localhost:5001/api/invoices?year=2024   # All 2024 invoices (JSON)
http://localhost:5001/api/obligations?year=2024  # All 2024 obligations
http://localhost:5001/api/payments?year=2024     # All 2024 payments
```

### View Data in SQLite
```bash
sqlite3 finance.db

# View invoices
SELECT invoice_number, date, gross_amount FROM invoices WHERE year='2024';

# View obligations by month
SELECT month, afa, tb, szocho, szja, total FROM nav_obligations WHERE year='2024' ORDER BY month;

# Count entries
SELECT COUNT(*) FROM invoices WHERE year='2024';

# Exit SQLite
.quit
```

### Manual Editing (via API)

#### Get Invoice
```bash
curl http://localhost:5001/api/invoices/123
```

#### Update Invoice
```bash
curl -X PUT http://localhost:5001/api/invoices/123 \
  -H "Content-Type: application/json" \
  -d '{"gross_amount": 127000, "notes": "Corrected"}'
```

#### Add New Invoice
```bash
curl -X POST http://localhost:5001/api/invoices \
  -H "Content-Type: application/json" \
  -d '{
    "invoice_number": "E-HG-2025-050",
    "year": "2025",
    "month": 3,
    "date": "2025-03-15",
    "client": "Client Name",
    "net_amount": 100000,
    "vat_amount": 27000,
    "gross_amount": 127000,
    "vat_rate": 27
  }'
```

#### Delete Invoice
```bash
curl -X DELETE http://localhost:5001/api/invoices/123
```

#### Update NAV Obligation
```bash
curl -X PUT http://localhost:5001/api/obligations/12 \
  -H "Content-Type: application/json" \
  -d '{"afa": 320000, "notes": "Corrected ÁFA"}'
```

#### Add Bank Payment
```bash
curl -X POST http://localhost:5001/api/payments \
  -H "Content-Type: application/json" \
  -d '{
    "year": "2025",
    "month": 3,
    "date": "2025-03-20",
    "payment_type": "afa",
    "amount": 300000,
    "description": "ÁFA payment"
  }'
```

### Reload from PDFs

When you add new PDFs or want to refresh data:

```bash
# In browser: Click "🔄 Reload Data" button

# Or via command line:
curl http://localhost:5001/api/reload
```

**Note:** This will NOT overwrite manually edited entries!

### Backup

```bash
# Backup database
cp finance.db "backups/finance_$(date +%Y%m%d).db"

# Restore from backup
cp backups/finance_20250115.db finance.db
```

### Re-migrate

If you want to reset and re-import everything:

```bash
# Delete database
rm finance.db

# Re-run migration
python3 migrate_to_db.py
```

## File Structure

```
Business finance/
├── finance.db              # SQLite database (created by migration)
├── app.py                  # Main Flask application
├── models.py               # Database models
├── database.py             # Database operations
├── extractor.py            # PDF extraction logic
├── migrate_to_db.py        # Migration script
├── start.sh                # Startup script
├── requirements.txt        # Python dependencies
├── README.md               # Full documentation
├── DATABASE_GUIDE.md       # Detailed database guide
└── QUICK_REFERENCE.md      # This file
```

## Data Source Types

Every entry has a `data_source` field:

- **pdf_extracted** - From PDF, will be updated on reload
- **manual_entry** - Manually created, protected from reload
- **manual_edited** - Was from PDF but edited, protected from reload

## Payment Types

- **afa** - ÁFA (VAT)
- **tb** - TB-járulék (Health insurance)
- **szocho** - SZOCHO (Social contribution)
- **szja** - SZJA (Personal income tax)
- **other_nav** - Other NAV payments

## Useful SQL Queries

```sql
-- Total income by year
SELECT year, SUM(gross_amount) FROM invoices GROUP BY year;

-- Total obligations by year
SELECT year, SUM(total) FROM nav_obligations GROUP BY year;

-- Total payments by year
SELECT year, SUM(amount) FROM bank_payments GROUP BY year;

-- Find unverified invoices
SELECT * FROM invoices WHERE verified = 0;

-- Find manually edited entries
SELECT * FROM invoices WHERE data_source = 'manual_edited';

-- Monthly summary for 2024
SELECT 
    i.month,
    SUM(i.gross_amount) as income,
    o.total as obligations,
    SUM(p.amount) as payments
FROM invoices i
LEFT JOIN nav_obligations o ON i.month = o.month AND i.year = o.year
LEFT JOIN bank_payments p ON i.month = p.month AND i.year = p.year
WHERE i.year = '2024'
GROUP BY i.month;
```

## Troubleshooting

### "Database not initialized"
```bash
python3 migrate_to_db.py
```

### Port 5001 already in use
```bash
# Find and kill the process
lsof -ti:5001 | xargs kill -9

# Or change port in app.py (last line)
```

### Migration errors
1. Check PDF files exist
2. Check file permissions
3. Look at error messages in migration output
4. Fix source files and re-run

### Can't edit in web UI
Use API calls (curl commands above) for now. Web editor UI coming soon!

## Tips

1. **Backup regularly** - especially before major changes
2. **Use notes field** - document why you made changes
3. **Mark as verified** - flag entries you've manually checked
4. **Check extraction logs** - see `/api/extraction-logs`
5. **Keep PDFs organized** - consistent naming helps extraction

## Getting Help

- **Full docs**: See README.md
- **Database details**: See DATABASE_GUIDE.md
- **Project summary**: See PROJECT_SUMMARY.md
- **Recent fixes**: See FIXES_APPLIED.md

## Database Choice

### SQLite (Default)
- ✅ No setup needed
- ✅ Single file database
- ✅ Perfect for single user
- ✅ Easy backup (just copy the file)

### PostgreSQL (Advanced)
- ✅ Better for multiple users
- ✅ More powerful features
- ✅ Better performance at scale
- ❌ Requires server setup

To switch: See DATABASE_GUIDE.md section "Switching to PostgreSQL"

## What's New in Database Edition

**Before:** Data extracted from PDFs on every startup
**After:** Fast database loading with manual edit capability

**New Features:**
- ✅ Persistent storage
- ✅ CRUD API for editing
- ✅ Data source tracking
- ✅ Protected manual edits
- ✅ Extraction logs
- ✅ Much faster loading

**Compatibility:**
- ✅ Same web interface
- ✅ Same data structure
- ✅ All existing features work
- ➕ Plus new editing capabilities

Enjoy your enhanced Business Finance Tracker! 🎉