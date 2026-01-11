"""
Data extraction module for invoices, NAV documents, and bank statements.
Extracts text from PDFs and RTF files and parses relevant financial information.
"""

import os
import re
import subprocess
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from pypdf import PdfReader


class DocumentExtractor:
    """Base class for document extraction"""

    def __init__(self, base_path: str):
        self.base_path = base_path

    def extract_pdf_text(self, filepath: str) -> str:
        """Extract text from PDF file"""
        try:
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            print(f"Error extracting PDF {filepath}: {e}")
            return ""

    def extract_rtf_text(self, filepath: str) -> str:
        """Extract text from RTF file using textutil (macOS)"""
        try:
            result = subprocess.run(
                ["textutil", "-convert", "txt", "-stdout", filepath],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                return result.stdout
            return ""
        except Exception as e:
            print(f"Error extracting RTF {filepath}: {e}")
            return ""

    def parse_amount(self, text: str) -> Optional[float]:
        """Parse Hungarian currency amount from text"""
        # Remove spaces and find numbers
        amount_match = re.search(r"([\d\s]+)[,.]?\d*\s*Ft", text.replace(" ", ""))
        if amount_match:
            amount_str = amount_match.group(1).replace(" ", "").replace(".", "")
            try:
                return float(amount_str)
            except:
                pass
        return None


class InvoiceExtractor(DocumentExtractor):
    """Extract data from invoices"""

    def extract_invoices(self, year: str) -> List[Dict]:
        """Extract all invoices for a given year"""
        invoices = []
        invoice_dir = os.path.join(self.base_path, "Invoices", year)

        if not os.path.exists(invoice_dir):
            return invoices

        for filename in sorted(os.listdir(invoice_dir)):
            if not filename.endswith(".pdf"):
                continue

            filepath = os.path.join(invoice_dir, filename)
            invoice_data = self.parse_invoice(filepath, filename)
            if invoice_data:
                invoices.append(invoice_data)

        return invoices

    def parse_invoice(self, filepath: str, filename: str) -> Optional[Dict]:
        """Parse single invoice"""
        text = self.extract_pdf_text(filepath)
        if not text:
            return None

        # Extract invoice number
        invoice_match = re.search(r"E-HG-(\d{4})-(\d+)", filename)
        if not invoice_match:
            return None

        year = invoice_match.group(1)
        number = invoice_match.group(2)

        # Extract date
        date_match = re.search(r"Kiállítás dátuma:\s*(\d{4})\.(\d{2})\.(\d{2})", text)
        date = None
        month = None
        if date_match:
            year_d, month_d, day_d = date_match.groups()
            date = f"{year_d}-{month_d}-{day_d}"
            month = int(month_d)

        # Extract amounts
        net_amount = None
        vat_amount = None
        gross_amount = None

        # Try to find "Összesen:" amounts
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if "Összesen:" in line and i + 1 < len(lines):
                # Look for pattern: Nettó ÁFA Bruttó or just amounts
                amount_line = (
                    lines[i]
                    if any(char.isdigit() for char in lines[i])
                    else lines[i + 1]
                )
                amounts = re.findall(r"([\d\s]+)", amount_line.replace(".", ""))
                if len(amounts) >= 3:
                    try:
                        net_amount = float(amounts[0].replace(" ", ""))
                        vat_amount = float(amounts[1].replace(" ", ""))
                        gross_amount = float(amounts[2].replace(" ", ""))
                    except:
                        pass

        # Fallback: look for explicit amounts in text
        if not gross_amount:
            gross_match = re.search(r"Összesen:\s*([\d\s]+)\s*Ft", text)
            if gross_match:
                gross_amount = float(gross_match.group(1).replace(" ", ""))

        # Extract VAT rate
        vat_rate = None
        vat_rate_match = re.search(r"áfa\s*(\d+)\s*%", text, re.IGNORECASE)
        if vat_rate_match:
            vat_rate = int(vat_rate_match.group(1))

        # Extract client
        client = None
        client_match = re.search(r"VEVŐ:\s*([^\n]+)", text)
        if client_match:
            client = client_match.group(1).strip()

        return {
            "filename": filename,
            "invoice_number": f"E-HG-{year}-{number}",
            "year": year,
            "month": month,
            "date": date,
            "client": client,
            "net_amount": net_amount,
            "vat_amount": vat_amount,
            "gross_amount": gross_amount,
            "vat_rate": vat_rate,
        }


class NAVExtractor(DocumentExtractor):
    """Extract data from NAV (accountant) documents"""

    def extract_nav_obligations(self, year: str) -> List[Dict]:
        """Extract all NAV obligations for a given year"""
        obligations = []
        nav_dir = os.path.join(self.base_path, "NAV", year)

        if not os.path.exists(nav_dir):
            return obligations

        # First, collect all RTF data (ÁFA) and PDF data (járulékok)
        monthly_data = {}

        for item in sorted(os.listdir(nav_dir)):
            item_path = os.path.join(nav_dir, item)

            # Handle RTF files (ÁFA info)
            if item.endswith(".rtf"):
                text = self.extract_rtf_text(item_path)
                obligation = self.parse_nav_rtf_document(text, item, year)
                if obligation and obligation.get("month"):
                    month = obligation["month"]
                    if month not in monthly_data:
                        monthly_data[month] = {}
                    # Merge data - keep existing values, only add new ones
                    for key, value in obligation.items():
                        if value is not None and value != 0:
                            if (
                                key not in monthly_data[month]
                                or monthly_data[month].get(key) is None
                            ):
                                monthly_data[month][key] = value

            # Handle RTFD folders (ÁFA info)
            elif item.endswith(".rtfd") and os.path.isdir(item_path):
                txt_rtf = os.path.join(item_path, "TXT.rtf")
                if os.path.exists(txt_rtf):
                    text = self.extract_rtf_text(txt_rtf)
                    obligation = self.parse_nav_rtf_document(text, item, year)
                    if obligation and obligation.get("month"):
                        month = obligation["month"]
                        if month not in monthly_data:
                            monthly_data[month] = {}
                        # Merge data - keep existing values, only add new ones
                        for key, value in obligation.items():
                            if value is not None and value != 0:
                                if (
                                    key not in monthly_data[month]
                                    or monthly_data[month].get(key) is None
                                ):
                                    monthly_data[month][key] = value

            # Handle PDF files (járulékok: TB, SZOCHO, SZJA)
            elif item.endswith(".PDF") and os.path.isfile(item_path):
                text = self.extract_pdf_text(item_path)
                jarulek_data = self.parse_nav_pdf_document(text, item, year)
                if jarulek_data and jarulek_data.get("month"):
                    month = jarulek_data["month"]
                    if month not in monthly_data:
                        monthly_data[month] = {}
                    # Merge data - keep existing values, only add new ones
                    for key, value in jarulek_data.items():
                        if value is not None and value != 0:
                            if (
                                key not in monthly_data[month]
                                or monthly_data[month].get(key) is None
                            ):
                                monthly_data[month][key] = value

        # Convert monthly_data to list and recalculate totals
        for month in sorted(monthly_data.keys()):
            data = monthly_data[month]
            # Recalculate total
            data["total"] = sum(
                [
                    data.get("afa", 0) or 0,
                    data.get("tb", 0) or 0,
                    data.get("szocho", 0) or 0,
                    data.get("szja", 0) or 0,
                ]
            )
            obligations.append(data)

        return obligations

    def parse_nav_rtf_document(
        self, text: str, filename: str, year: str
    ) -> Optional[Dict]:
        """Parse NAV RTF document (accountant emails) to extract ÁFA obligations"""
        if not text:
            return None

        # Extract date from email
        date_match = re.search(r"Dátum:\s*(\d{4})\.\s*(\w+)\s*(\d+)", text)
        month_name = None
        month_num = None

        if date_match:
            year_d, month_name, day = date_match.groups()
            # Convert Hungarian month names to numbers
            month_map = {
                "január": 1,
                "február": 2,
                "március": 3,
                "április": 4,
                "május": 5,
                "június": 6,
                "július": 7,
                "augusztus": 8,
                "szeptember": 9,
                "október": 10,
                "november": 11,
                "december": 12,
            }
            month_num = month_map.get(month_name.lower())

        # Try to extract month from filename
        if not month_num:
            month_match = re.search(r"(\d{2})", filename)
            if month_match:
                month_num = int(month_match.group(1))

        # Extract deadline
        deadline_match = re.search(r"határidő:?\s*(\d{2})\.(\d{2})", text)
        deadline = None
        if deadline_match:
            month_d, day_d = deadline_match.groups()
            deadline = f"{year}-{month_d}-{day_d}"

        # Extract amounts by type
        obligations_dict = {
            "filename": filename,
            "year": year,
            "month": month_num,
            "deadline": deadline,
            "afa": None,
            "tb": None,
            "szocho": None,
            "szja": None,
            "total": 0,
        }

        # ÁFA (VAT)
        afa_match = re.search(
            r"(?:Utalandó\s*)?ÁFA[^\d]*:?\s*(\d[\d\s\.]*)\s*Ft", text, re.IGNORECASE
        )
        if afa_match:
            try:
                obligations_dict["afa"] = float(
                    afa_match.group(1).replace(" ", "").replace(".", "")
                )
                obligations_dict["total"] += obligations_dict["afa"]
            except:
                pass

        # TB-járulék
        tb_match = re.search(
            r"TB[- ]járulék[^\d]*:?\s*(\d[\d\s\.]*)\s*Ft", text, re.IGNORECASE
        )
        if tb_match:
            try:
                obligations_dict["tb"] = float(
                    tb_match.group(1).replace(" ", "").replace(".", "")
                )
                obligations_dict["total"] += obligations_dict["tb"]
            except:
                pass

        # SZOCHO
        szocho_match = re.search(
            r"SZOCHO[^\d]*:?\s*(\d[\d\s\.]*)\s*Ft", text, re.IGNORECASE
        )
        if szocho_match:
            try:
                obligations_dict["szocho"] = float(
                    szocho_match.group(1).replace(" ", "").replace(".", "")
                )
                obligations_dict["total"] += obligations_dict["szocho"]
            except:
                pass

        # SZJA
        szja_match = re.search(
            r"SZJA[^\d]*:?\s*(\d[\d\s\.]*)\s*Ft", text, re.IGNORECASE
        )
        if szja_match:
            try:
                obligations_dict["szja"] = float(
                    szja_match.group(1).replace(" ", "").replace(".", "")
                )
                obligations_dict["total"] += obligations_dict["szja"]
            except:
                pass

        # Look for arrears (elmaradás)
        if "elmaradás" in text.lower():
            arrears_section = []
            lines = text.split("\n")
            for i, line in enumerate(lines):
                if "elmaradás" in line.lower() and i > 0:
                    arrears_section.append(lines[i - 1] + " " + line)

            obligations_dict["has_arrears"] = True
            obligations_dict["arrears_note"] = " | ".join(arrears_section)
        else:
            obligations_dict["has_arrears"] = False

        # Only return if we found at least one amount
        if obligations_dict["total"] > 0:
            return obligations_dict

        return None

    def parse_nav_pdf_document(
        self, text: str, filename: str, year: str
    ) -> Optional[Dict]:
        """Parse NAV PDF document to extract járulékok (TB, SZOCHO, SZJA)

        The filename indicates WHEN you pay, not WHAT PERIOD it's for.
        e.g., 01.PDF = payment due in January (for December data)
              02.PDF = payment due in February (for January data)
        """
        if not text:
            return None

        # Extract month from filename - this is the payment due month
        month_match = re.search(r"(\d{2})\.PDF", filename)
        if not month_match:
            return None

        payment_due_month = int(month_match.group(1))

        obligations_dict = {
            "filename": filename,
            "year": year,
            "month": payment_due_month,  # Month when payment is due
            "afa": None,
            "tb": None,
            "szocho": None,
            "szja": None,
            "total": 0,
            "source": "pdf_jarulek",
        }

        # Extract TB-járulék
        # Format: "Társ.bizt. járulék (átalányadózó egyéni vállalkozó)  18,50% 10032000-06055802          49 358 406"
        # The last 3 digits are the tax code (406), the first two groups are the amount
        tb_match = re.search(
            r"Társ\.bizt\.\s+járulék.*?10032000\s*-?\s*\d+\s+(\d+)\s+(\d+)\s+\d{3}",
            text,
        )
        if tb_match:
            try:
                # Combine the two number groups (e.g., "49 358" -> 49358)
                amount_str = tb_match.group(1) + tb_match.group(2)
                obligations_dict["tb"] = float(amount_str)
            except Exception as e:
                print(f"Error parsing TB in {filename}: {e}")

        # Extract SZOCHO
        # Format: "Fizetendő szociális hozzájárulási adó (átalányadózó) 10032000-06055912          39 020 258"
        # The last 3 digits are the tax code (258), the first two groups are the amount
        # Note: "Fizetendő" may have space before special character
        szocho_match = re.search(
            r"Fizetend\s*ő\s+szociális\s+hozzájárulási\s+adó.*?10032000\s*-?\s*\d+\s+(\d+)\s+(\d+)\s+\d{3}",
            text,
        )
        if szocho_match:
            try:
                amount_str = szocho_match.group(1) + szocho_match.group(2)
                obligations_dict["szocho"] = float(amount_str)
            except Exception as e:
                print(f"Error parsing SZOCHO in {filename}: {e}")

        # Extract SZJA
        # Format: "- Fizetendő SZJA (átalányadózó egyéni vállalkozó)  15,00% 10032000-06056353          77 064 103"
        # The last 3 digits are the tax code (103), the first two groups are the amount
        # Note: "Fizetendő" may have space before special character, bank account may have spaces
        szja_match = re.search(
            r"Fizetend\s*ő\s+SZJA.*?10032\d*\s*\d*\s*-?\s*\d+\s+(\d+)\s+(\d+)\s+\d{3}",
            text,
        )
        if szja_match:
            try:
                amount_str = szja_match.group(1) + szja_match.group(2)
                obligations_dict["szja"] = float(amount_str)
            except Exception as e:
                print(f"Error parsing SZJA in {filename}: {e}")

        # Calculate total
        obligations_dict["total"] = sum(
            [
                obligations_dict.get("tb", 0) or 0,
                obligations_dict.get("szocho", 0) or 0,
                obligations_dict.get("szja", 0) or 0,
            ]
        )

        # Only return if we found at least one amount
        if obligations_dict["total"] > 0:
            return obligations_dict

        return None


class BankStatementExtractor(DocumentExtractor):
    """Extract data from bank statements"""

    def extract_statements(self, year: str) -> List[Dict]:
        """Extract all bank statements for a given year"""
        statements = []
        bank_dir = os.path.join(self.base_path, "CIB", year)

        if not os.path.exists(bank_dir):
            return statements

        for filename in sorted(os.listdir(bank_dir)):
            if not filename.endswith(".pdf"):
                continue

            filepath = os.path.join(bank_dir, filename)
            statement_data = self.parse_statement(filepath, filename, year)
            if statement_data:
                statements.extend(statement_data)

        return statements

    def parse_statement(self, filepath: str, filename: str, year: str) -> List[Dict]:
        """Parse bank statement and extract transactions"""
        text = self.extract_pdf_text(filepath)
        if not text:
            return []

        # Extract month from filename
        month_match = re.search(r"(\d{2})", filename)
        month = int(month_match.group(1)) if month_match else None

        transactions = []
        lines = text.split("\n")

        i = 0
        while i < len(lines):
            line = lines[i]

            # Look for NAV payments - check current line and next few lines
            if "NAV" in line.upper():
                # Combine this line and next 5 lines to handle multi-line transactions
                block = " ".join(lines[i : min(i + 6, len(lines))])

                # Determine payment type from the block
                payment_type = None
                if "ÁFA" in block.upper() or "AFA" in block.upper():
                    payment_type = "afa"
                elif "SZOCHO" in block.upper():
                    payment_type = "szocho"
                elif "TB" in block.upper() and "SZOCHO" not in block.upper():
                    payment_type = "tb"
                elif "SZJA" in block.upper():
                    payment_type = "szja"
                else:
                    payment_type = "other_nav"

                # Extract date from the block
                date_match = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", block)

                # Extract amount (look for negative amounts which are outgoing payments)
                amount_match = re.search(r"-(\d{1,3}(?:\.\d{3})*),(\d{2})", block)

                if date_match and amount_match:
                    try:
                        year_t, month_t, day_t = date_match.groups()
                        date = f"{year_t}-{month_t}-{day_t}"

                        # Parse amount: remove thousand separators, convert comma to dot
                        amount_int = amount_match.group(1).replace(".", "")
                        amount_decimal = amount_match.group(2)
                        amount = float(f"{amount_int}.{amount_decimal}")

                        transactions.append(
                            {
                                "date": date,
                                "month": int(month_t),
                                "year": year_t,
                                "type": payment_type,
                                "amount": amount,
                                "description": line.strip(),
                                "source_file": filename,
                            }
                        )
                    except Exception as e:
                        print(f"Error parsing transaction in {filename}: {e}")
                        print(f"Block: {block[:200]}")

            i += 1

        return transactions


def extract_all_data(base_path: str) -> Dict:
    """Extract all financial data from all years"""

    invoice_extractor = InvoiceExtractor(base_path)
    nav_extractor = NAVExtractor(base_path)
    bank_extractor = BankStatementExtractor(base_path)

    data = {"invoices": {}, "nav_obligations": {}, "bank_payments": {}}

    # Extract for both years
    for year in ["2024", "2025"]:
        print(f"Extracting data for {year}...")

        data["invoices"][year] = invoice_extractor.extract_invoices(year)
        print(f"  Found {len(data['invoices'][year])} invoices")

        data["nav_obligations"][year] = nav_extractor.extract_nav_obligations(year)
        print(f"  Found {len(data['nav_obligations'][year])} NAV obligations")

        data["bank_payments"][year] = bank_extractor.extract_statements(year)
        print(f"  Found {len(data['bank_payments'][year])} bank payments")

    return data


if __name__ == "__main__":
    # Test extraction
    import sys

    base_path = sys.argv[1] if len(sys.argv) > 1 else "."

    data = extract_all_data(base_path)

    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)

    for year in ["2024", "2025"]:
        print(f"\n{year}:")
        print(f"  Invoices: {len(data['invoices'][year])}")
        print(f"  NAV Obligations: {len(data['nav_obligations'][year])}")
        print(f"  Bank Payments: {len(data['bank_payments'][year])}")
