# Troubleshooting Guide

## Issue: Only Income Showing After Migration

### Problem
After running `migrate_to_db.py`, the dashboard only shows invoice income but no NAV obligations or bank payments.

### Root Cause
The PDF extractor returns field names that don't match the database model:
- Extractor returns `source`, `document_type`, `source_file` fields
- Database models don't have these fields
- This causes SQLAlchemy to raise "invalid keyword argument" errors
- Migration continues but silently fails for obligations and payments

### Solution Applied

**Quick Fix:**
```bash
source venv/bin/activate
python3 fix_import.py
```

This script:
1. Extracts data from PDFs
2. Removes invalid fields (`source`, `document_type`, `source_file`)
3. Renames `type` to `payment_type` for bank payments
4. Imports the cleaned data

### What Was Fixed

**1. Field Name Mismatches:**
- `type` → `payment_type` (for bank payments)
- Removed: `source`, `document_type`, `source_file` (not in database model)

**2. Updated Files:**
- `migrate_to_db.py` - Now cleans data before import
- `app.py` - Fixed reload endpoint
- `fix_import.py` - Created to fix existing installations

### Verification

Check your data was imported:
```bash
sqlite3 finance.db << EOF
SELECT '=== 2024 Data ===' as info;
SELECT COUNT(*) as invoices FROM invoices WHERE year='2024';
SELECT COUNT(*) as obligations FROM nav_obligations WHERE year='2024';
SELECT COUNT(*) as payments FROM bank_payments WHERE year='2024';
EOF
```

Expected results for 2024:
- Invoices: 40
- Obligations: 12
- Payments: 47

### How to Prevent This

**When Adding New Fields to Extractor:**
1. Check if field exists in database model (see `models.py`)
2. Add to model if needed, or exclude from import
3. Test migration with sample data

**When Migrating:**
1. Check extraction logs in database:
   ```bash
   sqlite3 finance.db "SELECT * FROM extraction_logs ORDER BY id DESC LIMIT 1;"
   ```
2. Look for errors in the `errors` column
3. If errors found, run `fix_import.py`

## Common Import Errors

### Error: "invalid keyword argument for Invoice/NAVObligation/BankPayment"

**Cause:** Field name from extractor doesn't match database model

**Solution:** Add field to exclusion list in migration script:
```python
clean_data = {
    k: v
    for k, v in data.items()
    if k not in ["source", "document_type", "source_file", "your_field_here"]
}
```

### Error: "Database not found"

**Cause:** Migration not run yet

**Solution:**
```bash
python3 migrate_to_db.py
```

### Error: "No module named 'flask'"

**Cause:** Virtual environment not activated

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Error: Port 5001 already in use

**Cause:** App still running from previous session

**Solution:**
```bash
lsof -ti:5001 | xargs kill -9
./start.sh
```

## Data Verification Commands

### Check Data Counts
```bash
sqlite3 finance.db << EOF
.mode column
.headers on
SELECT year, 
       COUNT(DISTINCT invoice_number) as invoices,
       (SELECT COUNT(*) FROM nav_obligations o WHERE o.year = i.year) as obligations,
       (SELECT COUNT(*) FROM bank_payments p WHERE p.year = i.year) as payments
FROM invoices i
GROUP BY year;
EOF
```

### Check for Missing Data
```bash
# Check months with obligations
sqlite3 finance.db "SELECT year, month FROM nav_obligations WHERE year='2024' ORDER BY month;"

# Check months with payments
sqlite3 finance.db "SELECT year, month, COUNT(*) FROM bank_payments WHERE year='2024' GROUP BY year, month ORDER BY month;"
```

### Check Data Sources
```bash
# See what's PDF-extracted vs manual
sqlite3 finance.db << EOF
SELECT data_source, COUNT(*) as count 
FROM invoices 
GROUP BY data_source;
EOF
```

## Dashboard Showing Issues

### Only Income Visible

**Check 1: Data in Database?**
```bash
sqlite3 finance.db "SELECT COUNT(*) FROM nav_obligations;"
sqlite3 finance.db "SELECT COUNT(*) FROM bank_payments;"
```

If both return 0, run `python3 fix_import.py`

**Check 2: API Returning Data?**
```bash
curl http://localhost:5001/api/stats | python3 -m json.tool
```

Should show non-zero counts for obligations and payments.

**Check 3: Browser Cache?**
```
1. Open browser developer tools (F12)
2. Go to Network tab
3. Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
```

### Wrong Amounts Displayed

**Check database values:**
```bash
sqlite3 finance.db << EOF
SELECT month, afa, tb, szocho, szja, total 
FROM nav_obligations 
WHERE year='2024' 
ORDER BY month;
EOF
```

Compare with your NAV documents to verify accuracy.

### Missing Months

**Check extractor output:**
```bash
source venv/bin/activate
python3 -c "
from extractor import extract_all_data
import os
data = extract_all_data(os.getcwd())
print('2024 obligations:', len(data['nav_obligations']['2024']))
for obl in data['nav_obligations']['2024']:
    print(f\"  Month {obl['month']}: {obl['total']} Ft\")
"
```

## Logs and Debugging

### Check Extraction Logs
```bash
sqlite3 finance.db << EOF
.mode column
.headers on
SELECT extraction_date, year, invoices_extracted, obligations_extracted, payments_extracted, status
FROM extraction_logs
ORDER BY extraction_date DESC
LIMIT 5;
EOF
```

### View Errors from Last Extraction
```bash
sqlite3 finance.db "SELECT errors FROM extraction_logs ORDER BY extraction_date DESC LIMIT 1;" | head -20
```

### Enable Debug Mode
Edit `app.py`, change last line:
```python
app.run(debug=True, host="0.0.0.0", port=5001)
```

This shows detailed error messages in terminal.

## Re-importing Data

### Full Reset and Re-import
```bash
# Backup first!
cp finance.db finance_backup.db

# Delete and recreate
rm finance.db
python3 init_db.py
python3 migrate_to_db.py
```

### Just Re-import Obligations and Payments
```bash
# Keeps existing invoices, re-imports obligations and payments
python3 fix_import.py
```

### Reload from PDFs (preserves manual edits)
```bash
# In browser: Click "🔄 Reload Data" button
# Or via API:
curl http://localhost:5001/api/reload
```

## Performance Issues

### Slow Dashboard Loading

**Check database size:**
```bash
ls -lh finance.db
```

Should be < 1 MB for typical usage.

**Check query performance:**
```bash
sqlite3 finance.db "EXPLAIN QUERY PLAN SELECT * FROM invoices WHERE year='2024';"
```

### High Memory Usage

**Restart the app:**
```bash
# Find process
ps aux | grep app.py

# Kill it
kill <pid>

# Restart
./start.sh
```

## Getting Help

### Information to Collect

When asking for help, provide:

1. **Error message** (full text)
2. **Extraction log errors:**
   ```bash
   sqlite3 finance.db "SELECT errors FROM extraction_logs ORDER BY extraction_date DESC LIMIT 1;"
   ```
3. **Data counts:**
   ```bash
   sqlite3 finance.db "SELECT 'Invoices:', COUNT(*) FROM invoices; SELECT 'Obligations:', COUNT(*) FROM nav_obligations; SELECT 'Payments:', COUNT(*) FROM bank_payments;"
   ```
4. **Python version:**
   ```bash
   python3 --version
   ```
5. **Installed packages:**
   ```bash
   pip list
   ```

### Documentation References

- **SETUP_GUIDE.md** - Installation and setup
- **QUICK_REFERENCE.md** - Common commands
- **DATABASE_GUIDE.md** - Complete API documentation
- **README.md** - Main documentation

### Common Solutions Summary

| Problem | Solution |
|---------|----------|
| Only income showing | Run `python3 fix_import.py` |
| "Database not found" | Run `python3 migrate_to_db.py` |
| "No module named X" | `source venv/bin/activate && pip install -r requirements.txt` |
| Port in use | `lsof -ti:5001 \| xargs kill -9` |
| Wrong amounts | Check source PDFs, verify extraction |
| Missing months | Check if NAV files exist for those months |
| App won't start | Check terminal for errors, verify venv activated |

---

**Remember:** Always backup your database before major changes:
```bash
cp finance.db "backups/finance_$(date +%Y%m%d_%H%M%S).db"
```

---

**Last Updated:** January 2025
**Created for:** Business Finance Tracker Database Edition