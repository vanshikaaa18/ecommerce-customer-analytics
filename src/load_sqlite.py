"""Load cleaned CSV outputs into a portable SQLite database for SQL analysis."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


def main() -> None:
    transactions = pd.read_csv(PROCESSED / "clean_transactions.csv",
                               dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"}, low_memory=False)
    customers = pd.read_csv(PROCESSED / "customer_rfm.csv", dtype={"CustomerID": "string"})
    with sqlite3.connect(PROCESSED / "ecommerce_analytics.db") as connection:
        transactions.to_sql("transactions", connection, if_exists="replace", index=False)
        customers.to_sql("customer_rfm", connection, if_exists="replace", index=False)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_txn_invoice ON transactions(InvoiceNo)")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_txn_customer ON transactions(CustomerID)")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_txn_month ON transactions(order_month)")
    print("Created data/processed/ecommerce_analytics.db")


if __name__ == "__main__":
    main()
