# Mission Fraud Zero
## Tech Used
- Python (SQLite)
- Java
   ## Files
 - 'database.py': database aur tables banta hai
 -'test_database.py': database ka tests
  -'FraudDetection.java' :fraud check ka logic
  
## 🔗 Connect

- GitHub: https://github.com/niteshtripathi045-coder
- LinkedIn: https://www.linkedin.com/in/nitesh-tripathi-b6a1a4371
- HackerRank: https://www.hackerrank.com/profile/niteshtripathi01

## Mission Fraud Zero database

The Python database module uses SQLite, included with Python, and creates three
related tables: `vendors`, `invoices`, and `tax_records`.

Initialize the default database file:
python database.py

```bash
python database.py
```

Connect from Python:

```python
from database import connect_database, initialize_database

initialize_database()
connection = connect_database()
try:
    connection.execute(
        "INSERT INTO vendors (name, tax_id, email) VALUES (?, ?, ?)",
        ("Example Vendor", "TAX-001", "billing@example.com"),
    )
    connection.commit()
finally:
    connection.close()
```

Amounts are stored as integer cents and tax rates as basis points to avoid
floating-point rounding. Use `initialize_database(path)` and
`connect_database(path)` to work with a database file at a custom path.

Run the database tests with:

```bash
python -m unittest
```
