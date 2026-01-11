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
- 📈 Running totals showing debt accumulation over time
- 🔍 Click any month to see detailed breakdown
- ⚠️ Visual warnings for months with payment arrears

## Quick Start

The easiest way to get started:

```bash
./start.sh
```

This script will:
1. Check if Python 3 is installed
2. Install dependencies automatically if needed
3. Start the web server

Then open your browser and go to: **http://localhost:5001**

### Manual Installation

If you prefer to install manually:

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python3 app.py
   ```

3. **Open in browser:**
   ```
   http://localhost:5001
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

### Viewing Your Financial Data

1. **Start the application** (see Quick Start above)
2. **Switch between years** using the 2024/2025 buttons at the top
3. **View the dashboard** which shows:
   - **Stats Cards** at the top showing total income, obligations, payments, and current debt
   - **Monthly Overview Table** showing month-by-month breakdown
   - **Running Totals Table** showing how debt accumulated over time

### Understanding the Dashboard

- **Green numbers** = payments exceed obligations (good!)
- **Red numbers** = obligations exceed payments (debt)
- **⚠️ Warning icon** = month contains payment arrears mentioned by accountant
- **Click any month name** to see detailed invoices, obligations, and payments

### Adding New Documents

1. Place your PDF/RTF files in the appropriate folders:
   - `Invoices/2024/` or `Invoices/2025/` - Your issued invoices
   - `NAV/2024/` or `NAV/2025/` - Accountant emails (RTF or PDF)
   - `CIB/2024/` or `CIB/2025/` - Bank statements (PDF)

2. Click the **"🔄 Reload Data"** button in the web interface

### Analyzing Your Situation

Look at the **Running Totals** table to understand:
- How much income you generated each month
- How much tax you were supposed to pay
- How much you actually paid
- **Running Debt column** shows exactly when and how debt accumulated

## Understanding Hungarian Taxes

This tool tracks the following Hungarian tax types:

- **ÁFA (VAT)** - Value Added Tax, typically 27%
- **TB-járulék** - Health insurance contribution
- **SZOCHO** - Social contribution tax
- **SZJA** - Personal income tax (with exemption up to a threshold)

## Troubleshooting

**Port 5000 already in use?**
- The app uses port 5001 by default
- If that's also in use, edit `app.py` and change the port number

**Data not loading?**
- Make sure your PDFs are in the correct folders
- Check that files are named consistently
- Look at the terminal output for extraction errors

**Wrong amounts showing?**
- The parser works with standard Hungarian invoice/bank formats
- If you have custom formats, you may need to adjust the extraction logic in `extractor.py`

## Tech Stack

- **Backend:** Python 3, Flask
- **PDF Processing:** PyPDF
- **Frontend:** HTML, CSS, JavaScript
- **Data Storage:** In-memory (no database required, data extracted fresh each time)

## Git Repository

This project is version controlled with Git. To see the history:

```bash
git log --oneline
```

## Author

Built for Gábor Hódos - Hungarian solo entrepreneur

## License

Private use only