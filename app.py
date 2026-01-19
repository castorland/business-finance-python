"""
Business Finance Tracker - Main Flask Application (Database Version)
Tracks invoices, NAV obligations, and bank payments for Hungarian entrepreneurs
Now with database support and CRUD operations
"""

import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from database import (
    BankPaymentRepository,
    Database,
    ExtractionLogRepository,
    InvoiceRepository,
    NAVObligationRepository,
)
from extractor import extract_all_data
from models import DataSource

app = Flask(__name__)

# Initialize database
base_path = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_path, "finance.db")
db_url = f"sqlite:///{db_path}"

# Check if database exists
db_exists = os.path.exists(db_path)

db = Database(db_url)
if not db_exists:
    print("⚠️  Database not found. Please run 'python3 migrate_to_db.py' first!")

# Initialize repositories
invoice_repo = InvoiceRepository(db)
nav_repo = NAVObligationRepository(db)
payment_repo = BankPaymentRepository(db)
log_repo = ExtractionLogRepository(db)


def get_data_from_db(year: str):
    """Get all data for a year from database"""
    with db.get_session() as session:
        invoices = [inv.to_dict() for inv in invoice_repo.get_all(session, year=year)]
        obligations = [obl.to_dict() for obl in nav_repo.get_all(session, year=year)]
        payments = [pay.to_dict() for pay in payment_repo.get_all(session, year=year)]

    return {
        "invoices": {year: invoices},
        "nav_obligations": {year: obligations},
        "bank_payments": {year: payments},
    }


def calculate_monthly_summary(year: str):
    """Calculate monthly summary for a given year"""
    financial_data = get_data_from_db(year)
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
    summary = calculate_monthly_summary(year)
    return jsonify(summary)


@app.route("/api/running/<year>")
def api_running(year):
    """API endpoint for running totals"""
    running = calculate_running_totals(year)
    return jsonify(running)


@app.route("/api/details/<year>/<int:month>")
def api_details(year, month):
    """API endpoint for detailed month view"""
    financial_data = get_data_from_db(year)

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
    """Reload all data from PDFs and update database"""
    try:
        # Extract data from PDFs
        data = extract_all_data(base_path)

        counts = {"invoices": 0, "obligations": 0, "payments": 0}

        with db.get_session() as session:
            # Update invoices
            for year in ["2024", "2025"]:
                for invoice_data in data["invoices"].get(year, []):
                    invoice_repo.upsert_from_extraction(session, invoice_data)
                    counts["invoices"] += 1

                # Update obligations
                for obligation_data in data["nav_obligations"].get(year, []):
                    # Remove fields that don't exist in the model
                    clean_data = {
                        k: v
                        for k, v in obligation_data.items()
                        if k not in ["source", "document_type"]
                    }
                    nav_repo.upsert_from_extraction(session, clean_data)
                    counts["obligations"] += 1

                # Update payments
                for payment_data in data["bank_payments"].get(year, []):
                    # Clean and rename fields
                    clean_data = {
                        k: v
                        for k, v in payment_data.items()
                        if k not in ["source", "document_type", "source_file"]
                    }
                    # Rename 'type' to 'payment_type'
                    if "type" in clean_data:
                        clean_data["payment_type"] = clean_data.pop("type")
                    payment_repo.upsert_from_extraction(session, clean_data)
                    counts["payments"] += 1

        return jsonify(
            {
                "status": "success",
                "message": "Data reloaded from PDFs",
                "counts": counts,
            }
        )
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/stats")
def api_stats():
    """Get overall statistics"""
    stats = {}

    for year in ["2024", "2025"]:
        with db.get_session() as session:
            invoices = invoice_repo.get_all(session, year=year)
            obligations = nav_repo.get_all(session, year=year)
            payments = payment_repo.get_all(session, year=year)

            pdf_invoices = sum(
                1 for i in invoices if i.data_source == DataSource.PDF_EXTRACTED
            )
            manual_invoices = len(invoices) - pdf_invoices

            stats[year] = {
                "invoices": len(invoices),
                "obligations": len(obligations),
                "payments": len(payments),
                "pdf_invoices": pdf_invoices,
                "manual_invoices": manual_invoices,
            }

    return jsonify(stats)


# ============================================================================
# CRUD API ENDPOINTS - Invoices
# ============================================================================


@app.route("/api/invoices", methods=["GET"])
def get_invoices():
    """Get all invoices, optionally filtered by year/month"""
    year = request.args.get("year")
    month = request.args.get("month", type=int)

    with db.get_session() as session:
        invoices = invoice_repo.get_all(session, year=year, month=month)
        return jsonify([inv.to_dict() for inv in invoices])


@app.route("/api/invoices/<int:invoice_id>", methods=["GET"])
def get_invoice(invoice_id):
    """Get single invoice by ID"""
    with db.get_session() as session:
        invoice = invoice_repo.get_by_id(session, invoice_id)
        if invoice:
            return jsonify(invoice.to_dict())
        return jsonify({"error": "Invoice not found"}), 404


@app.route("/api/invoices", methods=["POST"])
def create_invoice():
    """Create new invoice"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_ENTRY

        with db.get_session() as session:
            invoice = invoice_repo.create(session, **data)
            return jsonify(invoice.to_dict()), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/invoices/<int:invoice_id>", methods=["PUT"])
def update_invoice(invoice_id):
    """Update existing invoice"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_EDITED

        with db.get_session() as session:
            invoice = invoice_repo.update(session, invoice_id, **data)
            if invoice:
                return jsonify(invoice.to_dict())
            return jsonify({"error": "Invoice not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/invoices/<int:invoice_id>", methods=["DELETE"])
def delete_invoice(invoice_id):
    """Delete invoice"""
    try:
        with db.get_session() as session:
            if invoice_repo.delete(session, invoice_id):
                return jsonify({"message": "Invoice deleted"}), 200
            return jsonify({"error": "Invoice not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ============================================================================
# CRUD API ENDPOINTS - NAV Obligations
# ============================================================================


@app.route("/api/obligations", methods=["GET"])
def get_obligations():
    """Get all obligations, optionally filtered by year/month"""
    year = request.args.get("year")
    month = request.args.get("month", type=int)

    with db.get_session() as session:
        obligations = nav_repo.get_all(session, year=year, month=month)
        return jsonify([obl.to_dict() for obl in obligations])


@app.route("/api/obligations/<int:obligation_id>", methods=["GET"])
def get_obligation(obligation_id):
    """Get single obligation by ID"""
    with db.get_session() as session:
        obligation = nav_repo.get_by_id(session, obligation_id)
        if obligation:
            return jsonify(obligation.to_dict())
        return jsonify({"error": "Obligation not found"}), 404


@app.route("/api/obligations", methods=["POST"])
def create_obligation():
    """Create new obligation"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_ENTRY

        with db.get_session() as session:
            obligation = nav_repo.create(session, **data)
            return jsonify(obligation.to_dict()), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/obligations/<int:obligation_id>", methods=["PUT"])
def update_obligation(obligation_id):
    """Update existing obligation"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_EDITED

        with db.get_session() as session:
            obligation = nav_repo.update(session, obligation_id, **data)
            if obligation:
                return jsonify(obligation.to_dict())
            return jsonify({"error": "Obligation not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/obligations/<int:obligation_id>", methods=["DELETE"])
def delete_obligation(obligation_id):
    """Delete obligation"""
    try:
        with db.get_session() as session:
            if nav_repo.delete(session, obligation_id):
                return jsonify({"message": "Obligation deleted"}), 200
            return jsonify({"error": "Obligation not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ============================================================================
# CRUD API ENDPOINTS - Bank Payments
# ============================================================================


@app.route("/api/payments", methods=["GET"])
def get_payments():
    """Get all payments, optionally filtered by year/month"""
    year = request.args.get("year")
    month = request.args.get("month", type=int)

    with db.get_session() as session:
        payments = payment_repo.get_all(session, year=year, month=month)
        return jsonify([pay.to_dict() for pay in payments])


@app.route("/api/payments/<int:payment_id>", methods=["GET"])
def get_payment(payment_id):
    """Get single payment by ID"""
    with db.get_session() as session:
        payment = payment_repo.get_by_id(session, payment_id)
        if payment:
            return jsonify(payment.to_dict())
        return jsonify({"error": "Payment not found"}), 404


@app.route("/api/payments", methods=["POST"])
def create_payment():
    """Create new payment"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_ENTRY

        with db.get_session() as session:
            payment = payment_repo.create(session, **data)
            return jsonify(payment.to_dict()), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/payments/<int:payment_id>", methods=["PUT"])
def update_payment(payment_id):
    """Update existing payment"""
    try:
        data = request.json
        data["data_source"] = DataSource.MANUAL_EDITED

        with db.get_session() as session:
            payment = payment_repo.update(session, payment_id, **data)
            if payment:
                return jsonify(payment.to_dict())
            return jsonify({"error": "Payment not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/payments/<int:payment_id>", methods=["DELETE"])
def delete_payment(payment_id):
    """Delete payment"""
    try:
        with db.get_session() as session:
            if payment_repo.delete(session, payment_id):
                return jsonify({"message": "Payment deleted"}), 200
            return jsonify({"error": "Payment not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ============================================================================
# EXTRACTION LOG ENDPOINTS
# ============================================================================


@app.route("/api/extraction-logs", methods=["GET"])
def get_extraction_logs():
    """Get extraction logs"""
    limit = request.args.get("limit", 50, type=int)

    with db.get_session() as session:
        logs = log_repo.get_all(session, limit=limit)
        return jsonify([log.to_dict() for log in logs])


if __name__ == "__main__":
    print("=" * 60)
    print("Hungarian Business Finance Tracker (Database Edition)")
    print("=" * 60)

    if not db_exists:
        print("\n⚠️  WARNING: Database not initialized!")
        print("\nPlease run the migration script first:")
        print("  python3 migrate_to_db.py")
        print("\nThis will import your PDF data into the database.")
        print("=" * 60 + "\n")
    else:
        print("\n✅ Database found")

        # Show quick stats
        try:
            with db.get_session() as session:
                inv_2024 = len(invoice_repo.get_all(session, year="2024"))
                inv_2025 = len(invoice_repo.get_all(session, year="2025"))
                print(f"\n📊 Database contains:")
                print(f"   2024: {inv_2024} invoices")
                print(f"   2025: {inv_2025} invoices")
        except:
            pass

        print("\n🌐 Starting web server...")
        print("\nOpen your browser and go to: http://localhost:5001")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 60 + "\n")

    app.run(debug=True, host="0.0.0.0", port=5001)
