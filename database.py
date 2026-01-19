"""
Database initialization and helper functions
Supports both SQLite and PostgreSQL
"""

import os
from contextlib import contextmanager
from typing import List, Optional

from sqlalchemy import create_engine, or_
from sqlalchemy.orm import Session, sessionmaker

from models import BankPayment, Base, DataSource, ExtractionLog, Invoice, NAVObligation


class Database:
    """Database manager for Business Finance Tracker"""

    def __init__(self, db_url: Optional[str] = None):
        """
        Initialize database connection

        Args:
            db_url: Database URL (e.g., 'sqlite:///finance.db' or 'postgresql://user:pass@localhost/finance')
                   If None, defaults to SQLite in current directory
        """
        if db_url is None:
            # Default to SQLite in the project directory
            base_path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_path, "finance.db")
            db_url = f"sqlite:///{db_path}"

        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def init_db(self):
        """Create all tables"""
        Base.metadata.create_all(self.engine)
        print(f"✅ Database initialized: {self.engine.url}")

    def drop_all(self):
        """Drop all tables (careful!)"""
        Base.metadata.drop_all(self.engine)
        print("⚠️  All tables dropped")

    @contextmanager
    def get_session(self):
        """Get database session with automatic cleanup"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()


class InvoiceRepository:
    """Repository for Invoice operations"""

    def __init__(self, db: Database):
        self.db = db

    def create(self, session: Session, **kwargs) -> Invoice:
        """Create new invoice"""
        invoice = Invoice(**kwargs)
        session.add(invoice)
        session.flush()
        return invoice

    def get_by_id(self, session: Session, invoice_id: int) -> Optional[Invoice]:
        """Get invoice by ID"""
        return session.query(Invoice).filter(Invoice.id == invoice_id).first()

    def get_by_invoice_number(
        self, session: Session, invoice_number: str
    ) -> Optional[Invoice]:
        """Get invoice by invoice number"""
        return (
            session.query(Invoice)
            .filter(Invoice.invoice_number == invoice_number)
            .first()
        )

    def get_all(
        self, session: Session, year: Optional[str] = None, month: Optional[int] = None
    ) -> List[Invoice]:
        """Get all invoices, optionally filtered by year/month"""
        query = session.query(Invoice)
        if year:
            query = query.filter(Invoice.year == year)
        if month:
            query = query.filter(Invoice.month == month)
        return query.order_by(Invoice.year, Invoice.month, Invoice.date).all()

    def update(self, session: Session, invoice_id: int, **kwargs) -> Optional[Invoice]:
        """Update invoice"""
        invoice = self.get_by_id(session, invoice_id)
        if invoice:
            for key, value in kwargs.items():
                if hasattr(invoice, key):
                    setattr(invoice, key, value)
            session.flush()
        return invoice

    def delete(self, session: Session, invoice_id: int) -> bool:
        """Delete invoice"""
        invoice = self.get_by_id(session, invoice_id)
        if invoice:
            session.delete(invoice)
            session.flush()
            return True
        return False

    def upsert_from_extraction(self, session: Session, invoice_data: dict) -> Invoice:
        """
        Insert or update invoice from PDF extraction
        Uses invoice_number as unique key
        """
        existing = self.get_by_invoice_number(session, invoice_data["invoice_number"])

        if existing:
            # Only update if it's still PDF-extracted (don't overwrite manual edits)
            if existing.data_source == DataSource.PDF_EXTRACTED:
                for key, value in invoice_data.items():
                    if hasattr(existing, key) and key != "id":
                        setattr(existing, key, value)
                return existing
            else:
                # Don't overwrite manually edited entries
                return existing
        else:
            # Create new invoice
            invoice_data["data_source"] = DataSource.PDF_EXTRACTED
            return self.create(session, **invoice_data)


class NAVObligationRepository:
    """Repository for NAV Obligation operations"""

    def __init__(self, db: Database):
        self.db = db

    def create(self, session: Session, **kwargs) -> NAVObligation:
        """Create new NAV obligation"""
        obligation = NAVObligation(**kwargs)
        session.add(obligation)
        session.flush()
        return obligation

    def get_by_id(
        self, session: Session, obligation_id: int
    ) -> Optional[NAVObligation]:
        """Get obligation by ID"""
        return (
            session.query(NAVObligation)
            .filter(NAVObligation.id == obligation_id)
            .first()
        )

    def get_by_year_month(
        self, session: Session, year: str, month: int
    ) -> Optional[NAVObligation]:
        """Get obligation by year and month"""
        return (
            session.query(NAVObligation)
            .filter(NAVObligation.year == year, NAVObligation.month == month)
            .first()
        )

    def get_all(
        self, session: Session, year: Optional[str] = None, month: Optional[int] = None
    ) -> List[NAVObligation]:
        """Get all obligations, optionally filtered by year/month"""
        query = session.query(NAVObligation)
        if year:
            query = query.filter(NAVObligation.year == year)
        if month:
            query = query.filter(NAVObligation.month == month)
        return query.order_by(NAVObligation.year, NAVObligation.month).all()

    def update(
        self, session: Session, obligation_id: int, **kwargs
    ) -> Optional[NAVObligation]:
        """Update obligation"""
        obligation = self.get_by_id(session, obligation_id)
        if obligation:
            for key, value in kwargs.items():
                if hasattr(obligation, key):
                    setattr(obligation, key, value)
            session.flush()
        return obligation

    def delete(self, session: Session, obligation_id: int) -> bool:
        """Delete obligation"""
        obligation = self.get_by_id(session, obligation_id)
        if obligation:
            session.delete(obligation)
            session.flush()
            return True
        return False

    def upsert_from_extraction(
        self, session: Session, obligation_data: dict
    ) -> NAVObligation:
        """
        Insert or update obligation from PDF extraction
        Uses year+month as unique key
        """
        existing = self.get_by_year_month(
            session, obligation_data["year"], obligation_data["month"]
        )

        if existing:
            # Only update if it's still PDF-extracted (don't overwrite manual edits)
            if existing.data_source == DataSource.PDF_EXTRACTED:
                for key, value in obligation_data.items():
                    if hasattr(existing, key) and key != "id":
                        setattr(existing, key, value)
                return existing
            else:
                # Don't overwrite manually edited entries
                return existing
        else:
            # Create new obligation
            obligation_data["data_source"] = DataSource.PDF_EXTRACTED
            return self.create(session, **obligation_data)


class BankPaymentRepository:
    """Repository for Bank Payment operations"""

    def __init__(self, db: Database):
        self.db = db

    def create(self, session: Session, **kwargs) -> BankPayment:
        """Create new bank payment"""
        payment = BankPayment(**kwargs)
        session.add(payment)
        session.flush()
        return payment

    def get_by_id(self, session: Session, payment_id: int) -> Optional[BankPayment]:
        """Get payment by ID"""
        return session.query(BankPayment).filter(BankPayment.id == payment_id).first()

    def get_all(
        self, session: Session, year: Optional[str] = None, month: Optional[int] = None
    ) -> List[BankPayment]:
        """Get all payments, optionally filtered by year/month"""
        query = session.query(BankPayment)
        if year:
            query = query.filter(BankPayment.year == year)
        if month:
            query = query.filter(BankPayment.month == month)
        return query.order_by(
            BankPayment.year, BankPayment.month, BankPayment.date
        ).all()

    def update(
        self, session: Session, payment_id: int, **kwargs
    ) -> Optional[BankPayment]:
        """Update payment"""
        payment = self.get_by_id(session, payment_id)
        if payment:
            for key, value in kwargs.items():
                if hasattr(payment, key):
                    setattr(payment, key, value)
            session.flush()
        return payment

    def delete(self, session: Session, payment_id: int) -> bool:
        """Delete payment"""
        payment = self.get_by_id(session, payment_id)
        if payment:
            session.delete(payment)
            session.flush()
            return True
        return False

    def upsert_from_extraction(
        self, session: Session, payment_data: dict
    ) -> BankPayment:
        """
        Insert or update payment from PDF extraction
        For payments, we might have duplicates, so use transaction_id if available
        """
        # If we have a transaction_id, check for existing
        if payment_data.get("transaction_id"):
            existing = (
                session.query(BankPayment)
                .filter(BankPayment.transaction_id == payment_data["transaction_id"])
                .first()
            )

            if existing:
                if existing.data_source == DataSource.PDF_EXTRACTED:
                    for key, value in payment_data.items():
                        if hasattr(existing, key) and key != "id":
                            setattr(existing, key, value)
                    return existing
                else:
                    return existing

        # Create new payment
        payment_data["data_source"] = DataSource.PDF_EXTRACTED
        return self.create(session, **payment_data)


class ExtractionLogRepository:
    """Repository for Extraction Log operations"""

    def __init__(self, db: Database):
        self.db = db

    def create(self, session: Session, **kwargs) -> ExtractionLog:
        """Create new extraction log"""
        log = ExtractionLog(**kwargs)
        session.add(log)
        session.flush()
        return log

    def get_latest(
        self, session: Session, year: Optional[str] = None
    ) -> Optional[ExtractionLog]:
        """Get latest extraction log"""
        query = session.query(ExtractionLog)
        if year:
            query = query.filter(ExtractionLog.year == year)
        return query.order_by(ExtractionLog.extraction_date.desc()).first()

    def get_all(self, session: Session, limit: int = 50) -> List[ExtractionLog]:
        """Get all extraction logs"""
        return (
            session.query(ExtractionLog)
            .order_by(ExtractionLog.extraction_date.desc())
            .limit(limit)
            .all()
        )
