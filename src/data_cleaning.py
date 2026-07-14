"""Clean Online Retail transactions and create analysis-ready datasets.

Usage:
    python src/data_cleaning.py

Input:  data/raw/online_retail.csv (or Kaggle's data.csv / Online Retail.xlsx)
Output: data/processed/clean_transactions.csv, data/processed/customer_rfm.csv,
        reports/data_quality_report.json and reports/data_cleaning_log.md
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

REQUIRED_COLUMNS = {
    "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
    "UnitPrice", "CustomerID", "Country",
}
REGION_MAP = {
    "United Kingdom": "United Kingdom",
    "France": "Europe", "Germany": "Europe", "EIRE": "Europe", "Spain": "Europe",
    "Netherlands": "Europe", "Belgium": "Europe", "Portugal": "Europe", "Italy": "Europe",
    "Australia": "Asia-Pacific", "New Zealand": "Asia-Pacific", "Japan": "Asia-Pacific",
    "Singapore": "Asia-Pacific", "Hong Kong": "Asia-Pacific",
    "USA": "North America", "Canada": "North America",
}


def find_input_file() -> Path:
    """Find a supported raw Kaggle download without modifying it."""
    candidates = [
        RAW_DIR / "online_retail.csv", RAW_DIR / "data.csv",
        RAW_DIR / "Online Retail.xlsx", RAW_DIR / "online_retail.xlsx",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "Dataset not found. Download it from Kaggle and save it as "
        "data/raw/online_retail.csv (or data.csv)."
    )


def read_source(path: Path) -> pd.DataFrame:
    """Load CSV/XLSX source and standardize column headers."""
    frame = pd.read_excel(path) if path.suffix.lower() == ".xlsx" else pd.read_csv(path, encoding="ISO-8859-1")
    frame.columns = frame.columns.str.strip()
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Source is missing required columns: {sorted(missing)}")
    return frame


def rfm_segment(row: pd.Series) -> str:
    """Assign an interpretable segment from quintile RFM scores (5 is best)."""
    if row["r_score"] >= 4 and row["f_score"] >= 4:
        return "Champions"
    if row["r_score"] >= 3 and row["f_score"] >= 3:
        return "Loyal Customers"
    if row["r_score"] >= 4 and row["f_score"] <= 2:
        return "New Customers"
    if row["r_score"] <= 2 and row["f_score"] >= 3:
        return "At Risk"
    if row["r_score"] <= 2:
        return "Hibernating"
    return "Potential Loyalists"


def build_rfm(sales: pd.DataFrame) -> pd.DataFrame:
    """Build one record per identified customer for customer analytics."""
    identified = sales.dropna(subset=["CustomerID"]).copy()
    snapshot_date = identified["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
    rfm = identified.groupby("CustomerID", as_index=False).agg(
        recency_days=("InvoiceDate", lambda values: (snapshot_date - values.max().normalize()).days),
        frequency=("InvoiceNo", "nunique"),
        monetary=("revenue", "sum"),
    )
    # rank(method='first') safely handles tied values before creating score buckets.
    labels = [1, 2, 3, 4, 5]
    rfm["r_score"] = pd.qcut(rfm["recency_days"].rank(method="first", ascending=False), 5, labels=labels).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=labels).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=labels).astype(int)
    rfm["segment"] = rfm.apply(rfm_segment, axis=1)
    return rfm.sort_values("monetary", ascending=False)


def clean_transactions(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean fields, flag anomalies, and retain valid sale transactions only."""
    audit: dict[str, int | float] = {"raw_rows": len(raw)}
    df = raw.copy()
    df = df.drop_duplicates()
    audit["exact_duplicate_rows_removed"] = audit["raw_rows"] - len(df)

    # Identifier fields are strings: this preserves leading zeroes and cancellation prefixes.
    for column in ["InvoiceNo", "StockCode", "Description", "CustomerID", "Country"]:
        df[column] = df[column].astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA})
    for column in ["Quantity", "UnitPrice"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    audit["invalid_dates"] = int(df["InvoiceDate"].isna().sum())
    audit["invalid_numeric_values"] = int(df[["Quantity", "UnitPrice"]].isna().any(axis=1).sum())

    # Cancelled invoices and non-positive values do not represent completed sales.
    is_cancelled = df["InvoiceNo"].str.startswith("C", na=False)
    invalid_sale = is_cancelled | (df["Quantity"] <= 0) | (df["UnitPrice"] <= 0)
    audit["cancelled_or_nonpositive_rows_excluded"] = int(invalid_sale.sum())
    df = df.loc[~invalid_sale].dropna(subset=["InvoiceNo", "StockCode", "InvoiceDate", "Quantity", "UnitPrice", "Country"])

    df["revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    q1, q3 = df["revenue"].quantile([0.25, 0.75])
    upper_fence = q3 + 1.5 * (q3 - q1)
    df["is_revenue_outlier"] = df["revenue"] > upper_fence
    audit["revenue_outliers_flagged_not_removed"] = int(df["is_revenue_outlier"].sum())
    audit["revenue_outlier_upper_fence"] = round(float(upper_fence), 2)

    df["order_date"] = df["InvoiceDate"].dt.normalize()
    df["order_month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["order_year"] = df["InvoiceDate"].dt.year
    df["order_quarter"] = "Q" + df["InvoiceDate"].dt.quarter.astype(str)
    df["day_of_week"] = df["InvoiceDate"].dt.day_name()
    df["region"] = df["Country"].map(REGION_MAP).fillna("Other International")
    df["category"] = df["StockCode"].str.extract(r"(^[A-Za-z]+)", expand=False).fillna("General Merchandise")
    # Dataset has no COGS, so this is an explicit scenario assumption, never actual profit.
    df["profit_proxy"] = (df["revenue"] * 0.30).round(2)
    audit["rows_in_clean_sales"] = len(df)
    audit["missing_customer_id_in_sales"] = int(df["CustomerID"].isna().sum())
    audit["clean_revenue"] = round(float(df["revenue"].sum()), 2)
    return df.sort_values(["InvoiceDate", "InvoiceNo"]).reset_index(drop=True), audit


def write_cleaning_log(audit: dict) -> None:
    """Write a human-readable audit trail explaining each treatment decision."""
    text = f"""# Data cleaning log

## Results

| Check | Result |
|---|---:|
| Raw rows | {audit['raw_rows']:,} |
| Exact duplicate rows removed | {audit['exact_duplicate_rows_removed']:,} |
| Invalid dates found | {audit['invalid_dates']:,} |
| Invalid numeric values found | {audit['invalid_numeric_values']:,} |
| Cancelled/non-positive rows excluded from sales | {audit['cancelled_or_nonpositive_rows_excluded']:,} |
| Revenue outliers flagged (retained) | {audit['revenue_outliers_flagged_not_removed']:,} |
| Clean sales rows | {audit['rows_in_clean_sales']:,} |
| Sales rows without customer ID | {audit['missing_customer_id_in_sales']:,} |

## Why these steps matter

1. **Duplicates:** exact repeats inflate revenue, orders, and product counts, so they are removed.
2. **Data types:** numeric coercion and date parsing make arithmetic and trend analysis reliable; malformed values are audited.
3. **Cancellations and non-positive sales:** they are not completed sales, so excluding them prevents revenue and AOV distortion. They remain quantified in the audit for operational follow-up.
4. **Missing customer IDs:** anonymous sales still contribute to revenue, but cannot validly be assigned to a customer, repeat-rate, or RFM metric.
5. **Outliers:** the IQR rule flags unusually large transaction lines. They are retained because wholesale/bulk orders can be genuine; analysts should compare results with and without the flag before excluding them.
6. **Features:** revenue enables commercial KPIs; calendar features enable trend analysis; region supports geographic rollups; RFM makes customer behavior actionable.
7. **Profit proxy:** the source has no cost of goods. A 30% scenario margin is labeled as a proxy and must be replaced with actual COGS before financial reporting.
"""
    (REPORTS_DIR / "data_cleaning_log.md").write_text(text, encoding="utf-8")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    source = find_input_file()
    logging.info("Reading %s", source.name)
    clean, audit = clean_transactions(read_source(source))
    rfm = build_rfm(clean)
    clean.to_csv(PROCESSED_DIR / "clean_transactions.csv", index=False)
    rfm.to_csv(PROCESSED_DIR / "customer_rfm.csv", index=False)
    (REPORTS_DIR / "data_quality_report.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    write_cleaning_log(audit)
    logging.info("Created %s cleaned transactions and %s customer RFM rows", f"{len(clean):,}", f"{len(rfm):,}")


if __name__ == "__main__":
    main()
