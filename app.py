"""
Business Finance Tracker - Main Flask Application
Tracks invoices, NAV obligations, and bank payments for Hungarian entrepreneurs
"""

import os
from datetime import datetime

from flask import Flask, jsonify, render_template

from extractor import extract_all_data

app = Flask(__name__)

# Global data store
financial_data = None


def load_financial_data():
    """Load all financial data from documents"""
    global financial_data
    base_path = os.path.dirname(os.path.abspath(__file__))
    financial_data = extract_all_data(base_path)
    return financial_data


def calculate_monthly_summary(year: str):
    """Calculate monthly summary for a given year"""
    if not financial_data:
        load_financial_data()

    summary = {}

    # Initialize all months
    for month in range(1, 13):
        summary[month] = {
            "month": month,
            "month_name": datetime(2000, month, 1).strftime("%B"),
            "income_net": 0,
            "income_vat": 0,
            "income_gross": 0,
            "invoice_count": 0,
            "obligations": {"afa": 0, "tb": 0, "szocho": 0, "szja": 0, "total": 0},
            "payments": {
                "afa": 0,
                "tb": 0,
                "szocho": 0,
                "szja": 0,
                "other_nav": 0,
                "total": 0,
            },
            "balance": 0,
            "has_arrears": False,
        }

    # Sum up invoices
    for invoice in financial_data["invoices"].get(year, []):
        month = invoice.get("month")
        if month:
            summary[month]["invoice_count"] += 1
            summary[month]["income_net"] += invoice.get("net_amount") or 0
            summary[month]["income_vat"] += invoice.get("vat_amount") or 0
            summary[month]["income_gross"] += invoice.get("gross_amount") or 0

    # Sum up NAV obligations
    for obligation in financial_data["nav_obligations"].get(year, []):
        month = obligation.get("month")
        if month:
            summary[month]["obligations"]["afa"] += obligation.get("afa") or 0
            summary[month]["obligations"]["tb"] += obligation.get("tb") or 0
            summary[month]["obligations"]["szocho"] += obligation.get("szocho") or 0
            summary[month]["obligations"]["szja"] += obligation.get("szja") or 0
            summary[month]["obligations"]["total"] += obligation.get("total") or 0
            if obligation.get("has_arrears"):
                summary[month]["has_arrears"] = True

    # Sum up bank payments
    for payment in financial_data["bank_payments"].get(year, []):
        month = payment.get("month")
        payment_type = payment.get("type")
        amount = payment.get("amount", 0)

        if month and payment_type:
            summary[month]["payments"][payment_type] += amount
            summary[month]["payments"]["total"] += amount

    # Calculate balance for each month
    for month in range(1, 13):
        summary[month]["balance"] = (
            summary[month]["income_gross"] - summary[month]["obligations"]["total"]
        )

    return summary


def calculate_running_totals(year: str):
    """Calculate running totals and debt accumulation"""
    monthly = calculate_monthly_summary(year)

    running_income = 0
    running_obligations = 0
    running_payments = 0
    running_debt = 0

    results = []

    for month in range(1, 13):
        month_data = monthly[month]

        running_income += month_data["income_gross"]
        running_obligations += month_data["obligations"]["total"]
        running_payments += month_data["payments"]["total"]
        running_debt = running_obligations - running_payments

        results.append(
            {
                "month": month,
                "month_name": month_data["month_name"],
                "running_income": running_income,
                "running_obligations": running_obligations,
                "running_payments": running_payments,
                "running_debt": running_debt,
                "monthly_income": month_data["income_gross"],
                "monthly_obligations": month_data["obligations"]["total"],
                "monthly_payments": month_data["payments"]["total"],
                "has_arrears": month_data["has_arrears"],
            }
        )

    return results


@app.route("/")
def index():
    """Main dashboard page"""
    return render_template("index.html")


@app.route("/api/summary/<year>")
def api_summary(year):
    """API endpoint for monthly summary"""
    if not financial_data:
        load_financial_data()

    summary = calculate_monthly_summary(year)
    return jsonify(summary)


@app.route("/api/running/<year>")
def api_running(year):
    """API endpoint for running totals"""
    if not financial_data:
        load_financial_data()

    running = calculate_running_totals(year)
    return jsonify(running)


@app.route("/api/details/<year>/<int:month>")
def api_details(year, month):
    """API endpoint for detailed month view"""
    if not financial_data:
        load_financial_data()

    details = {"invoices": [], "obligations": [], "payments": []}

    # Filter invoices for this month
    for invoice in financial_data["invoices"].get(year, []):
        if invoice.get("month") == month:
            details["invoices"].append(invoice)

    # Filter obligations
    for obligation in financial_data["nav_obligations"].get(year, []):
        if obligation.get("month") == month:
            details["obligations"].append(obligation)

    # Filter payments
    for payment in financial_data["bank_payments"].get(year, []):
        if payment.get("month") == month:
            details["payments"].append(payment)

    return jsonify(details)


@app.route("/api/reload")
def api_reload():
    """Reload all data from files"""
    load_financial_data()
    return jsonify({"status": "success", "message": "Data reloaded"})


@app.route("/api/stats")
def api_stats():
    """Get overall statistics"""
    if not financial_data:
        load_financial_data()

    stats = {
        "2024": {
            "invoices": len(financial_data["invoices"].get("2024", [])),
            "obligations": len(financial_data["nav_obligations"].get("2024", [])),
            "payments": len(financial_data["bank_payments"].get("2024", [])),
        },
        "2025": {
            "invoices": len(financial_data["invoices"].get("2025", [])),
            "obligations": len(financial_data["nav_obligations"].get("2025", [])),
            "payments": len(financial_data["bank_payments"].get("2025", [])),
        },
    }

    return jsonify(stats)


if __name__ == "__main__":
    print("=" * 60)
    print("Hungarian Business Finance Tracker")
    print("=" * 60)
    print("\nLoading financial data...")

    load_financial_data()

    print("\nStarting web server...")
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")

    app.run(debug=True, host="0.0.0.0", port=5000)
