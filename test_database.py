import sqlite3
import tempfile
import unittest
from pathlib import Path

from database import connect_database, initialize_database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"
        initialize_database(self.database_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialization_is_idempotent_and_tables_are_connected(self):
        initialize_database(self.database_path)

        with connect_database(self.database_path) as connection:
            tables = {
                row["name"]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
            self.assertTrue({"vendors", "invoices", "tax_records"} <= tables)

            vendor = connection.execute(
                "INSERT INTO vendors (name, tax_id) VALUES (?, ?)",
                ("Example Vendor", "TAX-001"),
            )
            vendor_id = vendor.lastrowid
            invoice = connection.execute(
                """
                INSERT INTO invoices (vendor_id, invoice_number, issue_date, subtotal_cents)
                VALUES (?, ?, ?, ?)
                """,
                (vendor_id, "INV-001", "2026-01-15", 12500),
            )
            invoice_id = invoice.lastrowid
            connection.execute(
                """
                INSERT INTO tax_records
                    (invoice_id, jurisdiction, tax_type, rate_basis_points, tax_amount_cents)
                VALUES (?, ?, ?, ?, ?)
                """,
                (invoice_id, "CA", "sales", 825, 1031),
            )

            result = connection.execute(
                """
                SELECT vendors.name, invoices.invoice_number, tax_records.tax_amount_cents
                FROM vendors
                JOIN invoices USING (vendor_id)
                JOIN tax_records USING (invoice_id)
                """
            ).fetchone()
            self.assertEqual(
                (result["name"], result["invoice_number"], result["tax_amount_cents"]),
                ("Example Vendor", "INV-001", 1031),
            )

    def test_invoice_requires_an_existing_vendor(self):
        with connect_database(self.database_path) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    """
                    INSERT INTO invoices (vendor_id, invoice_number, issue_date, subtotal_cents)
                    VALUES (?, ?, ?, ?)
                    """,
                    (999, "INV-ORPHAN", "2026-01-15", 100),
                )


if __name__ == "__main__":
    unittest.main()
