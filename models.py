"""
Database models for Business Finance Tracker
Supports both SQLite and PostgreSQL
"""

import enum
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Enum, Float, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class DataSource(enum.Enum):
    """Source of the data entry"""

    PDF_EXTRACTED = "pdf_extracted"
    MANUAL_ENTRY = "manual_entry"
    MANUAL_EDITED = "manual_edited"


class Invoice(Base):
    """Invoice data model"""

    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)

    # Basic info
    filename = Column(String(255))
    invoice_number = Column(String(50), unique=True, nullable=False)
    year = Column(String(4), nullable=False)
    month = Column(Integer, nullable=False)
    date = Column(String(10))  # YYYY-MM-DD format

    # Client info
    client = Column(String(255))

    # Amounts
    net_amount = Column(Float)
    vat_amount = Column(Float)
    gross_amount = Column(Float)
    vat_rate = Column(Integer)  # Percentage (e.g., 27)

    # Metadata
    data_source = Column(
        Enum(DataSource), default=DataSource.PDF_EXTRACTED, nullable=False
    )
    verified = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "filename": self.filename,
            "invoice_number": self.invoice_number,
            "year": self.year,
            "month": self.month,
            "date": self.date,
            "client": self.client,
            "net_amount": self.net_amount,
            "vat_amount": self.vat_amount,
            "gross_amount": self.gross_amount,
            "vat_rate": self.vat_rate,
            "data_source": self.data_source.value if self.data_source else None,
            "verified": self.verified,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class NAVObligation(Base):
    """NAV tax obligation data model"""

    __tablename__ = "nav_obligations"

    id = Column(Integer, primary_key=True)

    # Basic info
    filename = Column(String(255))
    year = Column(String(4), nullable=False)
    month = Column(Integer, nullable=False)
    deadline = Column(String(10))  # YYYY-MM-DD format

    # Tax amounts
    afa = Column(Float, default=0)  # ÁFA (VAT)
    tb = Column(Float, default=0)  # TB-járulék (Health insurance)
    szocho = Column(Float, default=0)  # SZOCHO (Social contribution)
    szja = Column(Float, default=0)  # SZJA (Personal income tax)
    total = Column(Float, default=0)

    # Flags
    has_arrears = Column(Boolean, default=False)
    arrears_note = Column(Text)

    # Metadata
    data_source = Column(
        Enum(DataSource), default=DataSource.PDF_EXTRACTED, nullable=False
    )
    verified = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "filename": self.filename,
            "year": self.year,
            "month": self.month,
            "deadline": self.deadline,
            "afa": self.afa,
            "tb": self.tb,
            "szocho": self.szocho,
            "szja": self.szja,
            "total": self.total,
            "has_arrears": self.has_arrears,
            "arrears_note": self.arrears_note,
            "data_source": self.data_source.value if self.data_source else None,
            "verified": self.verified,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class BankPayment(Base):
    """Bank payment data model"""

    __tablename__ = "bank_payments"

    id = Column(Integer, primary_key=True)

    # Basic info
    filename = Column(String(255))
    year = Column(String(4), nullable=False)
    month = Column(Integer, nullable=False)
    date = Column(String(10))  # YYYY-MM-DD format

    # Payment details
    payment_type = Column(String(50))  # afa, tb, szocho, szja, other_nav
    amount = Column(Float, nullable=False)
    description = Column(Text)
    transaction_id = Column(String(100))

    # Metadata
    data_source = Column(
        Enum(DataSource), default=DataSource.PDF_EXTRACTED, nullable=False
    )
    verified = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "filename": self.filename,
            "year": self.year,
            "month": self.month,
            "date": self.date,
            "type": self.payment_type,
            "amount": self.amount,
            "description": self.description,
            "transaction_id": self.transaction_id,
            "data_source": self.data_source.value if self.data_source else None,
            "verified": self.verified,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class ExtractionLog(Base):
    """Log of PDF extraction runs"""

    __tablename__ = "extraction_logs"

    id = Column(Integer, primary_key=True)

    extraction_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    year = Column(String(4), nullable=False)

    # Counts
    invoices_extracted = Column(Integer, default=0)
    obligations_extracted = Column(Integer, default=0)
    payments_extracted = Column(Integer, default=0)

    # Status
    status = Column(String(50))  # success, partial, failed
    errors = Column(Text)

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "extraction_date": self.extraction_date.isoformat()
            if self.extraction_date
            else None,
            "year": self.year,
            "invoices_extracted": self.invoices_extracted,
            "obligations_extracted": self.obligations_extracted,
            "payments_extracted": self.payments_extracted,
            "status": self.status,
            "errors": self.errors,
        }
