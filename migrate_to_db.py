"""
Migration script to import existing PDF data into database
Run this once to populate the database from your existing PDFs
"""

import os
import sys
from datetime import datetime

from database import (
    BankPaymentRepository,
    Database,
    ExtractionLogRepository,
    InvoiceRepository,
    NAVObligationRepository,
)
from extractor import extract_all_data
from models import DataSource


def migrate_data(db: Database, base_path: str, year: str):
    """
    Migrate data for a specific year from PDFs to database

    Args:
        db: Database instance
        base_path: Base path to project directory
        year: Year to migrate (e.g., '2024', '2025')
    """
    print(f"\n{'=' * 60}")
    print(f"Migrating data for {year}")
    print(f"{'=' * 60}\n")

    # Extract data from PDFs
    print("📄 Extracting data from PDFs...")
    data = extract_all_data(base_path)

    # Initialize repositories
    invoice_repo = InvoiceRepository(db)
    nav_repo = NAVObligationRepository(db)
    payment_repo = BankPaymentRepository(db)
    log_repo = ExtractionLogRepository(db)

    counts = {"invoices": 0, "obligations": 0, "payments": 0}
    errors = []

    with db.get_session() as session:
        # Migrate invoices
        print(f"\n📋 Migrating invoices for {year}...")
        for invoice_data in data["invoices"].get(year, []):
            try:
                invoice = invoice_repo.upsert_from_extraction(session, invoice_data)
                counts["invoices"] += 1
                if counts["invoices"] % 10 == 0:
                    print(f"   Processed {counts['invoices']} invoices...")
            except Exception as e:
                error_msg = (
                    f"Error migrating invoice {invoice_data.get('invoice_number')}: {e}"
                )
                print(f"   ⚠️  {error_msg}")
                errors.append(error_msg)

        print(f"   ✅ Migrated {counts['invoices']} invoices")

        # Migrate NAV obligations
        print(f"\n💼 Migrating NAV obligations for {year}...")
        for obligation_data in data["nav_obligations"].get(year, []):
            try:
                # Remove fields that don't exist in the model
                clean_data = {
                    k: v
                    for k, v in obligation_data.items()
                    if k not in ["source", "document_type"]
                }
                obligation = nav_repo.upsert_from_extraction(session, clean_data)
                counts["obligations"] += 1
            except Exception as e:
                error_msg = f"Error migrating obligation for {obligation_data.get('year')}-{obligation_data.get('month')}: {e}"
                print(f"   ⚠️  {error_msg}")
                errors.append(error_msg)

        print(f"   ✅ Migrated {counts['obligations']} NAV obligations")

        # Migrate bank payments
        print(f"\n🏦 Migrating bank payments for {year}...")
        for payment_data in data["bank_payments"].get(year, []):
            try:
                # Clean and rename fields
                clean_data = {
                    k: v
                    for k, v in payment_data.items()
                    if k not in ["source", "document_type", "source_file"]
                }
                # Rename 'type' to 'payment_type'
                if "type" in clean_data:
                    clean_data["payment_type"] = clean_data.pop("type")
                payment = payment_repo.upsert_from_extraction(session, clean_data)
                counts["payments"] += 1
                if counts["payments"] % 20 == 0:
                    print(f"   Processed {counts['payments']} payments...")
            except Exception as e:
                error_msg = f"Error migrating payment: {e}"
                print(f"   ⚠️  {error_msg}")
                errors.append(error_msg)

        print(f"   ✅ Migrated {counts['payments']} bank payments")

        # Log the extraction
        print(f"\n📝 Creating extraction log...")
        log_data = {
            "year": year,
            "invoices_extracted": counts["invoices"],
            "obligations_extracted": counts["obligations"],
            "payments_extracted": counts["payments"],
            "status": "success" if not errors else "partial",
            "errors": "\n".join(errors) if errors else None,
        }
        log_repo.create(session, **log_data)

    print(f"\n{'=' * 60}")
    print(f"Migration Summary for {year}")
    print(f"{'=' * 60}")
    print(f"✅ Invoices:       {counts['invoices']}")
    print(f"✅ Obligations:    {counts['obligations']}")
    print(f"✅ Payments:       {counts['payments']}")
    if errors:
        print(f"\n⚠️  {len(errors)} errors occurred (see above)")
    else:
        print(f"\n🎉 Migration completed successfully!")
    print(f"{'=' * 60}\n")


def verify_migration(db: Database, year: str):
    """
    Verify migration by showing summary statistics

    Args:
        db: Database instance
        year: Year to verify
    """
    print(f"\n{'=' * 60}")
    print(f"Verification for {year}")
    print(f"{'=' * 60}\n")

    invoice_repo = InvoiceRepository(db)
    nav_repo = NAVObligationRepository(db)
    payment_repo = BankPaymentRepository(db)

    with db.get_session() as session:
        invoices = invoice_repo.get_all(session, year=year)
        obligations = nav_repo.get_all(session, year=year)
        payments = payment_repo.get_all(session, year=year)

        print(f"📊 Database contains:")
        print(f"   Invoices:      {len(invoices)}")
        print(f"   Obligations:   {len(obligations)}")
        print(f"   Payments:      {len(payments)}")

        # Show data sources
        if invoices:
            pdf_count = sum(
                1 for i in invoices if i.data_source == DataSource.PDF_EXTRACTED
            )
            manual_count = len(invoices) - pdf_count
            print(f"\n   Invoice sources:")
            print(f"     PDF extracted:   {pdf_count}")
            print(f"     Manual entries:  {manual_count}")

        # Show monthly breakdown
        if obligations:
            print(f"\n   Obligations by month:")
            for obl in sorted(obligations, key=lambda x: x.month):
                print(
                    f"     {obl.month:02d}: ÁFA={obl.afa:,.0f} TB={obl.tb:,.0f} "
                    f"SZOCHO={obl.szocho:,.0f} SZJA={obl.szja:,.0f} "
                    f"Total={obl.total:,.0f} Ft"
                )

    print(f"\n{'=' * 60}\n")


def main():
    """Main migration function"""
    print("\n" + "=" * 60)
    print("Business Finance Tracker - Database Migration")
    print("=" * 60)
    print("\nThis script will import your PDF data into the database.")
    print("You can run it multiple times - it will update existing records.")
    print("\n⚠️  Manual edits will NOT be overwritten!")
    print("=" * 60)

    # Get base path
    base_path = os.path.dirname(os.path.abspath(__file__))

    # Choose database type
    print("\nChoose database type:")
    print("  1. SQLite (recommended, no setup needed)")
    print("  2. PostgreSQL (advanced, requires running PostgreSQL server)")
    choice = input("\nEnter choice (1 or 2, default=1): ").strip() or "1"

    db_url = None
    if choice == "2":
        print("\nPostgreSQL connection details:")
        host = input("  Host (default=localhost): ").strip() or "localhost"
        port = input("  Port (default=5432): ").strip() or "5432"
        database = input("  Database name (default=finance): ").strip() or "finance"
        user = input("  Username (default=postgres): ").strip() or "postgres"
        password = input("  Password: ").strip()

        db_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"
        print(f"\n📍 Will use PostgreSQL: {database} on {host}:{port}")
    else:
        db_path = os.path.join(base_path, "finance.db")
        db_url = f"sqlite:///{db_path}"
        print(f"\n📍 Will use SQLite: {db_path}")

    # Initialize database
    print("\n🔧 Initializing database...")
    db = Database(db_url)
    db.init_db()

    # Choose years to migrate
    print("\nWhich year(s) do you want to migrate?")
    print("  1. 2024 only")
    print("  2. 2025 only")
    print("  3. Both 2024 and 2025")
    year_choice = input("\nEnter choice (1, 2, or 3, default=3): ").strip() or "3"

    years = []
    if year_choice == "1":
        years = ["2024"]
    elif year_choice == "2":
        years = ["2025"]
    else:
        years = ["2024", "2025"]

    # Confirm
    print(f"\n📋 Will migrate: {', '.join(years)}")
    confirm = input("Continue? (y/n, default=y): ").strip().lower() or "y"

    if confirm != "y":
        print("❌ Migration cancelled")
        return

    # Run migration
    for year in years:
        try:
            migrate_data(db, base_path, year)
            verify_migration(db, year)
        except Exception as e:
            print(f"\n❌ Error migrating {year}: {e}")
            import traceback

            traceback.print_exc()

    print("\n✅ All migrations completed!")
    print("\nYou can now:")
    print("  1. Run './start.sh' to use the web interface")
    print("  2. Edit data through the web UI")
    print("  3. Re-run this script to update from PDFs")
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Migration cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
