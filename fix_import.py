#!/usr/bin/env python3
"""
Fix script to import missing NAV obligations and bank payments
Run this after the initial migration to complete the data import
"""

import os
import sys

from database import (
    BankPaymentRepository,
    Database,
    ExtractionLogRepository,
    NAVObligationRepository,
)
from extractor import extract_all_data


def main():
    print("=" * 60)
    print("Fix Import - NAV Obligations and Bank Payments")
    print("=" * 60)

    # Get database
    base_path = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_path, "finance.db")

    if not os.path.exists(db_path):
        print("\n❌ Database not found. Please run migrate_to_db.py first!")
        sys.exit(1)

    db_url = f"sqlite:///{db_path}"
    db = Database(db_url)

    # Initialize repositories
    nav_repo = NAVObligationRepository(db)
    payment_repo = BankPaymentRepository(db)
    log_repo = ExtractionLogRepository(db)

    # Extract data
    print("\n📄 Extracting data from PDFs...")
    data = extract_all_data(base_path)

    print("✅ Extraction complete")

    # Import data
    counts = {"obligations": 0, "payments": 0}
    errors = []

    print("\n💼 Importing NAV obligations...")
    with db.get_session() as session:
        for year in ["2024", "2025"]:
            for obligation_data in data["nav_obligations"].get(year, []):
                try:
                    # Remove invalid fields that don't exist in the database model
                    clean_data = {
                        k: v
                        for k, v in obligation_data.items()
                        if k not in ["source", "document_type"]
                    }
                    nav_repo.upsert_from_extraction(session, clean_data)
                    counts["obligations"] += 1
                except Exception as e:
                    error_msg = f"Obligation {obligation_data.get('year')}-{obligation_data.get('month')}: {e}"
                    errors.append(error_msg)

    print(f"✅ Imported {counts['obligations']} NAV obligations")

    print("\n🏦 Importing bank payments...")
    with db.get_session() as session:
        for year in ["2024", "2025"]:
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

                    payment_repo.upsert_from_extraction(session, clean_data)
                    counts["payments"] += 1
                except Exception as e:
                    error_msg = f"Payment: {e}"
                    errors.append(error_msg)

    print(f"✅ Imported {counts['payments']} bank payments")

    # Summary
    print("\n" + "=" * 60)
    print("Import Summary")
    print("=" * 60)
    print(f"NAV Obligations: {counts['obligations']}")
    print(f"Bank Payments:   {counts['payments']}")

    if errors:
        print(f"\n⚠️  {len(errors)} errors occurred")
        print("\nFirst 5 errors:")
        for err in errors[:5]:
            print(f"  - {err}")
    else:
        print("\n🎉 All data imported successfully!")

    print("=" * 60)

    # Verify import
    print("\n📊 Verification:")
    with db.get_session() as session:
        for year in ["2024", "2025"]:
            obls = nav_repo.get_all(session, year=year)
            pays = payment_repo.get_all(session, year=year)
            print(f"  {year}: {len(obls)} obligations, {len(pays)} payments")

    print("\n✅ Done! Now restart your app to see the data.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
