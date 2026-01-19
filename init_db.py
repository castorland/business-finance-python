#!/usr/bin/env python3
"""
Simple database initialization script
Creates empty database with all tables
"""

import os

from database import Database


def main():
    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)

    # Get paths
    base_path = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_path, "finance.db")
    db_url = f"sqlite:///{db_path}"

    # Check if database exists
    if os.path.exists(db_path):
        print(f"\n⚠️  Database already exists: {db_path}")
        response = input("Delete and recreate? (y/n): ").strip().lower()
        if response == "y":
            os.remove(db_path)
            print("✅ Old database deleted")
        else:
            print("❌ Cancelled")
            return

    # Create database
    print(f"\n🔧 Creating database: {db_path}")
    db = Database(db_url)
    db.init_db()

    print("\n✅ Database initialized successfully!")
    print("\nTables created:")
    print("  - invoices")
    print("  - nav_obligations")
    print("  - bank_payments")
    print("  - extraction_logs")

    print("\n" + "=" * 60)
    print("Next steps:")
    print("=" * 60)
    print("1. Run migration to import PDF data:")
    print("   python3 migrate_to_db.py")
    print("\n2. Or start the app (with empty database):")
    print("   python3 app.py")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
