import sqlite3
from pathlib import Path


DEFAULT_DATABASE_PATH = Path(__file__).with_name("mission_fraud_zero.db")


def connect_database(database_path=DEFAULT_DATABASE_PATH):
    """Open the Mission Fraud Zero SQLite database with foreign keys enabled."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path=DEFAULT_DATABASE_PATH):
    """Create the vendors, invoices, and tax_records tables if needed."""
    connection = connect_database(database_path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS vendors (
                vendor_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                tax_id TEXT UNIQUE,
                email TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id INTEGER PRIMARY KEY,
                vendor_id INTEGER NOT NULL
                    REFERENCES vendors(vendor_id) ON DELETE RESTRICT,
                invoice_number TEXT NOT NULL,
                issue_date TEXT NOT NULL,
                due_date TEXT,
                currency TEXT NOT NULL DEFAULT 'USD',
                subtotal_cents INTEGER NOT NULL CHECK (subtotal_cents >= 0),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'approved', 'paid', 'rejected')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (vendor_id, invoice_number)
            );

            CREATE TABLE IF NOT EXISTS tax_records (
                tax_record_id INTEGER PRIMARY KEY,
                invoice_id INTEGER NOT NULL
                    REFERENCES invoices(invoice_id) ON DELETE RESTRICT,
                jurisdiction TEXT NOT NULL,
                tax_type TEXT NOT NULL,
                rate_basis_points INTEGER NOT NULL CHECK (rate_basis_points >= 0),
                tax_amount_cents INTEGER NOT NULL CHECK (tax_amount_cents >= 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized at {DEFAULT_DATABASE_PATH}")
