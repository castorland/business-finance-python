# Setup Guide - Virtual Environment & Database

## 🎯 Quick Start (Recommended)

### Step 1: Create Virtual Environment

```bash
cd "/Users/hgabor/Projektek/Business finance"
python3 -m venv venv
```

This creates an isolated Python environment in the `venv/` folder.

### Step 2: Activate Virtual Environment

```bash
source venv/bin/activate
```

You'll see `(venv)` in your terminal prompt, indicating the virtual environment is active.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- Flask 3.0.0
- pypdf 3.17.4
- SQLAlchemy 2.0.36
- Flask-SQLAlchemy 3.1.1

### Step 4: Initialize Database (First Time)

**Option A - Quick Empty Database:**
```bash
python3 init_db.py
```

**Option B - Full Migration with PDF Import:**
```bash
python3 migrate_to_db.py
```

This will:
- Ask which database (SQLite recommended)
- Ask which years to import (2024, 2025, or both)
- Extract all PDF data
- Import into database
- Show verification summary

### Step 5: Start the Application

```bash
python3 app.py
```

Or use the startup script (it activates venv automatically):
```bash
./start.sh
```

### Step 6: Open in Browser

```
http://localhost:5001
```

## 📝 Understanding Virtual Environments

### What is a Virtual Environment?

A virtual environment (venv) is an isolated Python installation that keeps your project's dependencies separate from system Python. This prevents conflicts and version issues.

### Why Use Virtual Environment?

✅ **Avoids "externally-managed-environment" error** on macOS/Linux
✅ **Isolates dependencies** - won't affect other Python projects
✅ **Easy cleanup** - just delete the venv folder
✅ **Reproducible** - same versions across different machines
✅ **Professional practice** - industry standard approach

### Virtual Environment Commands

**Activate:**
```bash
source venv/bin/activate
```

**Deactivate:**
```bash
deactivate
```

**Check if active:**
```bash
which python
# Should show: /Users/hgabor/Projektek/Business finance/venv/bin/python
```

**Delete and recreate:**
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 🔧 Troubleshooting

### "externally-managed-environment" Error

**Problem:** Can't install packages with pip

**Solution:** Use virtual environment (this guide!)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### "command not found: python3"

**Problem:** Python 3 not installed

**Solution (macOS):**
```bash
brew install python3
```

**Solution (Linux):**
```bash
sudo apt-get install python3 python3-venv
```

### "No module named 'flask'"

**Problem:** Virtual environment not activated or packages not installed

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "Database not found"

**Problem:** Need to run migration first

**Solution:**
```bash
source venv/bin/activate
python3 migrate_to_db.py
```

Or for quick empty database:
```bash
python3 init_db.py
```

### Port 5001 Already in Use

**Problem:** Another process using port 5001

**Solution:**
```bash
# Find and kill the process
lsof -ti:5001 | xargs kill -9

# Or change port in app.py (last line)
```

### SQLAlchemy Import Error (Python 3.14)

**Problem:** SQLAlchemy 2.0.23 doesn't support Python 3.14

**Solution:** Update to 2.0.36+ (already in requirements.txt)
```bash
pip install --upgrade SQLAlchemy==2.0.36
```

## 📦 Dependencies Explained

### Flask (3.0.0)
Web framework for the application
- Handles HTTP requests
- Serves the dashboard
- Provides REST API

### pypdf (3.17.4)
PDF text extraction library
- Reads invoice PDFs
- Extracts NAV documents
- Parses bank statements

### SQLAlchemy (2.0.36)
Database ORM (Object-Relational Mapper)
- Maps Python objects to database tables
- Provides database abstraction
- Works with SQLite and PostgreSQL

### Flask-SQLAlchemy (3.1.1)
Flask integration for SQLAlchemy
- Simplifies database setup
- Manages database sessions
- Provides Flask-specific utilities

## 🗂️ File Structure After Setup

```
Business finance/
├── venv/                    # Virtual environment (created)
│   ├── bin/
│   ├── lib/
│   └── ...
├── finance.db              # SQLite database (created by migration)
├── app.py                  # Main application
├── models.py               # Database models
├── database.py             # Database operations
├── extractor.py            # PDF extraction
├── migrate_to_db.py        # Migration script
├── init_db.py              # Quick DB initialization
├── start.sh                # Startup script
├── requirements.txt        # Dependencies
├── templates/
│   └── index.html         # Web interface
├── Invoices/
│   ├── 2024/
│   └── 2025/
├── NAV/
│   ├── 2024/
│   └── 2025/
└── CIB/
    ├── 2024/
    └── 2025/
```

## 🔄 Daily Workflow

### Starting Work

```bash
cd "/Users/hgabor/Projektek/Business finance"
source venv/bin/activate
./start.sh
# Open http://localhost:5001
```

### Stopping Work

```bash
# Press Ctrl+C to stop the server
deactivate  # Exit virtual environment
```

### Adding New PDFs

```bash
# 1. Add PDFs to appropriate folders
# 2. Start the app
source venv/bin/activate
./start.sh

# 3. In browser, click "🔄 Reload Data"
# Or via API:
curl http://localhost:5001/api/reload
```

## 🎓 Best Practices

### 1. Always Activate Virtual Environment

Before running any Python command:
```bash
source venv/bin/activate
```

### 2. Keep Dependencies Updated

Check for updates periodically:
```bash
pip list --outdated
```

### 3. Backup Database

Before major changes:
```bash
cp finance.db "backups/finance_$(date +%Y%m%d).db"
```

### 4. Git Ignore Virtual Environment

The `.gitignore` file already excludes:
- `venv/`
- `*.db`
- `__pycache__/`

### 5. Use Requirements File

When adding new packages:
```bash
pip install some-package
pip freeze > requirements.txt
```

## 🐍 Python Version Compatibility

**Tested with:**
- Python 3.10+ ✅
- Python 3.11 ✅
- Python 3.12 ✅
- Python 3.13 ✅
- Python 3.14 ✅ (with SQLAlchemy 2.0.36+)

**Minimum version:** Python 3.10

**Check your version:**
```bash
python3 --version
```

## 🔐 Virtual Environment vs System Python

### System Python (❌ Not Recommended)
```bash
pip3 install flask  # May fail with "externally-managed-environment"
python3 app.py      # Uses system packages
```

Problems:
- Permission errors
- Package conflicts
- Can break system tools
- Hard to manage versions

### Virtual Environment (✅ Recommended)
```bash
python3 -m venv venv
source venv/bin/activate
pip install flask   # Installs in venv only
python3 app.py      # Uses venv packages
```

Benefits:
- No permission issues
- Isolated packages
- Safe experimentation
- Easy cleanup

## 📚 Additional Resources

### Documentation
- **README.md** - Main documentation
- **DATABASE_GUIDE.md** - Complete database guide
- **QUICK_REFERENCE.md** - Command cheat sheet
- **DATABASE_ENHANCEMENT.md** - Feature overview
- **IMPLEMENTATION_COMPLETE.md** - Implementation details

### Python Virtual Environments
- Official docs: https://docs.python.org/3/library/venv.html
- Tutorial: https://realpython.com/python-virtual-environments-a-primer/

### SQLAlchemy
- Official docs: https://docs.sqlalchemy.org/
- Tutorial: https://docs.sqlalchemy.org/en/20/tutorial/

### Flask
- Official docs: https://flask.palletsprojects.com/
- Tutorial: https://flask.palletsprojects.com/en/3.0.x/tutorial/

## ✅ Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment created (`python3 -m venv venv`)
- [ ] Virtual environment activated (`source venv/bin/activate`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Database initialized (`python3 init_db.py` or `python3 migrate_to_db.py`)
- [ ] Application starts successfully (`python3 app.py`)
- [ ] Browser opens dashboard (http://localhost:5001)
- [ ] PDFs in correct folders
- [ ] Data visible in dashboard

## 🎉 You're Ready!

Once you complete the checklist above, your Business Finance Tracker is fully operational with:

✅ Virtual environment isolation
✅ Database storage
✅ PDF extraction
✅ Web dashboard
✅ CRUD API
✅ Manual editing capability

**Next:** Try the application and start analyzing your finances!

---

**Created:** January 2025
**Purpose:** Guide for virtual environment setup and database initialization
**For:** Gábor Hódos - Hungarian Solo Entrepreneur