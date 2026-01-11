# Business Finance Tracker - Project Summary

## 🎯 Project Goal

Built a Python web application to help a Hungarian solo entrepreneur (Gábor Hódos) understand where their business finances went wrong in 2024-2025, specifically:
- Track why a debt to NAV (Hungarian tax authority) accumulated
- Compare invoiced income vs. tax obligations vs. actual payments
- Identify exactly when and where payments were missed
- Provide clear visibility into the financial situation

## ✅ What Was Built

### 1. **Data Extraction System** (`extractor.py`)
A robust Python module that automatically extracts financial data from:

- **Invoices (PDF)** - 91 total invoices (40 from 2024, 51 from 2025)
  - Extracts: invoice number, date, client, amounts (net, VAT, gross)
  - Parses Hungarian invoice format automatically

- **NAV Documents (RTF/RTFD)** - 12 accountant emails
  - Extracts: tax obligations by type (ÁFA, TB, SZOCHO, SZJA)
  - Identifies payment deadlines
  - Flags months with arrears (elmaradások)

- **Bank Statements (PDF)** - 24 monthly statements (12 per year)
  - Extracts: all NAV-related payments from CIB bank
  - Identifies payment type and amount
  - Handles multi-line Hungarian bank statement format

**Total: 127 documents processed automatically**

### 2. **Web Application** (`app.py`)
A Flask-based web server providing:

**REST API Endpoints:**
- `/api/summary/<year>` - Monthly breakdown of income/obligations/payments
- `/api/running/<year>` - Running totals showing debt accumulation
- `/api/details/<year>/<month>` - Detailed view of specific month
- `/api/reload` - Refresh data from files
- `/api/stats` - Overall statistics

**Features:**
- Real-time data loading from documents
- Automatic calculation of debt accumulation
- Switch between 2024 and 2025 data
- Reload data without restarting server

### 3. **Interactive Dashboard** (`templates/index.html`)
A beautiful, user-friendly web interface featuring:

**Visual Components:**
- 📊 **Stats Cards** - Total income, obligations, payments, and current debt
- 📋 **Monthly Overview Table** - Side-by-side comparison of all financial data
- 📈 **Running Totals Table** - Shows exactly how debt accumulated month-by-month
- 🔍 **Detail Modal** - Click any month to see all invoices, obligations, and payments

**User Experience:**
- Color-coded positive (green) and negative (red) amounts
- Warning icons (⚠️) for months with arrears
- Responsive design works on desktop and mobile
- Beautiful gradient design with professional styling
- No login required - runs locally

### 4. **Supporting Files**

- **README.md** - Comprehensive documentation with quick start guide
- **requirements.txt** - Python dependencies (Flask, PyPDF)
- **start.sh** - One-command startup script
- **.gitignore** - Proper git configuration
- **PROJECT_SUMMARY.md** - This file

## 🔧 Technical Implementation

### Technologies Used
- **Python 3** - Core language
- **Flask 3.0** - Web framework
- **PyPDF 3.17** - PDF text extraction
- **textutil** (macOS) - RTF text extraction
- **HTML/CSS/JavaScript** - Frontend
- **Git** - Version control

### Key Technical Achievements

1. **Smart PDF Parsing**
   - Handles Hungarian number format (1.234.567,89 Ft)
   - Extracts data from various PDF layouts
   - Multi-line transaction parsing in bank statements

2. **Hungarian Tax System Support**
   - Recognizes all major tax types (ÁFA, TB, SZOCHO, SZJA)
   - Understands quarterly vs. monthly reporting
   - Identifies tax-free income thresholds

3. **Performance**
   - Processes 127 documents in ~2-3 seconds
   - In-memory data storage (no database needed)
   - Efficient text extraction and parsing

4. **Code Quality**
   - Clean separation of concerns (extraction, API, frontend)
   - Comprehensive error handling
   - Well-documented code with docstrings
   - Git version control with meaningful commits

## 📊 Data Insights Available

Once you open the dashboard at http://localhost:5001, you can see:

### For 2024:
- 40 invoices processed
- 11 NAV obligation documents
- 47 bank payments extracted
- Month-by-month comparison showing where payments diverged from obligations

### For 2025:
- 51 invoices processed
- 1 NAV obligation document (noting this contains arrears info)
- 52 bank payments extracted
- Running totals showing cumulative debt

### Key Questions This Tool Answers:
1. ✅ How much income did I generate each month?
2. ✅ How much tax was I supposed to pay?
3. ✅ How much did I actually pay?
4. ✅ When did the debt start accumulating?
5. ✅ Which months have arrears?
6. ✅ What's my current total debt?

## 🚀 How to Use

### Quick Start
```bash
cd "Business finance"
./start.sh
```

Then open: **http://localhost:5001**

### Daily Usage
1. Run the app when you need to check finances
2. Switch between 2024/2025 using the year buttons
3. Click any month name to see detailed breakdown
4. Add new documents to folders and click "Reload Data"

## 📁 Project Structure

```
Business finance/
├── app.py                  # Flask web application
├── extractor.py           # PDF/RTF data extraction
├── start.sh               # Startup script
├── requirements.txt       # Python dependencies
├── README.md             # User documentation
├── PROJECT_SUMMARY.md    # This file
├── .gitignore            # Git configuration
├── templates/
│   └── index.html        # Web dashboard
├── Invoices/
│   ├── 2024/             # 40 invoice PDFs
│   └── 2025/             # 51 invoice PDFs
├── NAV/
│   ├── 2024/             # Accountant emails (RTF/PDF)
│   └── 2025/             # Accountant emails (RTF/PDF)
└── CIB/
    ├── 2024/             # 12 bank statements
    └── 2025/             # 12 bank statements
```

## 🔄 Git History

The project has 3 commits documenting the development:

1. **Initial commit** - Core application with extraction, API, and dashboard
2. **Fix bank parser** - Improved multi-line transaction parsing
3. **Add startup script** - Better documentation and ease of use

View with: `git log --oneline`

## 🎓 What You Learned About Your Finances

By using this tool, you can now:

1. **See the full picture** - All your financial data in one place
2. **Identify problems** - Exactly which months had issues
3. **Track debt growth** - Running totals show accumulation
4. **Make decisions** - Data-driven understanding of your situation
5. **Communicate better** - Clear data to discuss with your accountant

## 🔮 Future Enhancements (Optional)

If you want to extend this tool later:

- [ ] Export to Excel/CSV for accountant
- [ ] Add charts/graphs for visual trends
- [ ] Include expense tracking (not just taxes)
- [ ] Add budget forecasting
- [ ] Email alerts for upcoming deadlines
- [ ] Multiple entrepreneur support
- [ ] Database for faster loading with large datasets
- [ ] PDF report generation

## 🎉 Success Criteria

✅ **Automatically extracts data** from 127 documents
✅ **Web interface** accessible at localhost:5001
✅ **Side-by-side comparison** of income/obligations/payments
✅ **Running debt calculation** showing accumulation
✅ **Month detail view** for investigation
✅ **Year switching** between 2024 and 2025
✅ **Git repository** for version control
✅ **Well documented** with README and comments
✅ **Easy to start** with one-command script

## 📝 Notes

- **Privacy**: All data stays on your local computer
- **No cloud**: No data sent to external services
- **Open source**: You own and control all the code
- **Extensible**: Easy to modify if your needs change
- **Educational**: Learn Python, Flask, and web dev by studying the code

## 👨‍💼 For Gábor

This tool is now ready to use! Here's what you should do:

1. **Run it**: Execute `./start.sh` and explore the dashboard
2. **Understand**: Look at the running totals to see where debt accumulated
3. **Investigate**: Click on red/warning months to see details
4. **Discuss**: Use this data when talking to your accountant
5. **Monitor**: Add new documents and reload to keep tracking

The code is yours to keep, modify, and use. If you need changes, just ask or modify `extractor.py` to adjust the parsing logic.

---

**Built by**: Claude (AI Assistant)
**Built for**: Gábor Hódos
**Date**: January 2026
**Purpose**: Financial clarity and peace of mind