# Hungarian Business Finance Tracker

A simple web application to track and reconcile business finances for Hungarian entrepreneurs.

## Purpose

This tool helps you understand your business finances by extracting and visualizing data from:
- **Invoices** - Your issued invoices (income)
- **NAV communications** - Tax obligations from your accountant
- **Bank statements** - Actual payments made

It shows you side-by-side what you earned, what you should have paid, and what you actually paid, making it easy to spot discrepancies and understand where debts accumulated.

## Features

- 📄 Automatic PDF and RTF extraction
- 💰 Monthly income/expense tracking
- 🔍 Debt accumulation analysis
- 📊 Visual comparison of obligations vs payments
- 🇭🇺 Hungarian tax system aware (ÁFA, TB, SZOCHO, SZJA)

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Open in browser:**
   ```
   http://localhost:5000
   ```

## Document Structure

The application expects your documents organized like this:

```
Business finance/
├── Invoices/
│   ├── 2024/
│   │   └── *.pdf (your issued invoices)
│   └── 2025/
├── NAV/
│   ├── 2024/
│   │   └── *.pdf, *.rtf (accountant emails with tax obligations)
│   └── 2025/
└── CIB/
    ├── 2024/
    │   └── *.pdf (bank statements)
    └── 2025/
```

## Usage

1. Place your PDF/RTF files in the appropriate folders
2. Run the app
3. View the dashboard to see:
   - Monthly income from invoices
   - Tax obligations by type (ÁFA, TB, SZOCHO, SZJA)
   - Actual bank payments
   - Running debt calculations

## Tech Stack

- **Backend:** Python 3, Flask
- **PDF Processing:** PyPDF
- **Frontend:** HTML, CSS, JavaScript
- **Data Storage:** In-memory (no database required)

## Author

Built for Gábor Hódos - Hungarian solo entrepreneur

## License

Private use only