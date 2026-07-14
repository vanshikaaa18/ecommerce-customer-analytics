"""Interactive E-Commerce Customer Behavior Analytics dashboard."""
from __future__ import annotations

from pathlib import Path
import io
import sys
import zipfile

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
KAGGLE_DOWNLOAD_URL = "https://www.kaggle.com/api/v1/datasets/download/carrie1/ecommerce-data"


def create_cloud_data() -> None:
    """Download the public source and generate app data when running on Streamlit Cloud.

    The repository deliberately excludes source and derived data. This keeps the
    deployment reproducible while respecting the Kaggle dataset's distribution terms.
    """
    from src.data_cleaning import build_rfm, clean_transactions, read_source

    raw_dir = ROOT / "data" / "raw"
    processed_dir = ROOT / "data" / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    response = requests.get(KAGGLE_DOWNLOAD_URL, timeout=120)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        csv_name = next(name for name in archive.namelist() if name.lower().endswith(".csv"))
        (raw_dir / "online_retail.csv").write_bytes(archive.read(csv_name))
    clean, _ = clean_transactions(read_source(raw_dir / "online_retail.csv"))
    clean.to_csv(processed_dir / "clean_transactions.csv", index=False)
    build_rfm(clean).to_csv(processed_dir / "customer_rfm.csv", index=False)
st.set_page_config(page_title="E-Commerce Analytics", page_icon="🛍️", layout="wide")


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load outputs created by src/data_cleaning.py."""
    transaction_path = ROOT / "data" / "processed" / "clean_transactions.csv"
    customer_path = ROOT / "data" / "processed" / "customer_rfm.csv"
    if not transaction_path.exists() or not customer_path.exists():
        create_cloud_data()
    transactions = pd.read_csv(transaction_path, parse_dates=["InvoiceDate", "order_date"],
                               dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"}, low_memory=False)
    rfm = pd.read_csv(customer_path, dtype={"CustomerID": "string"})
    return transactions, rfm


def main() -> None:
    st.title("E-Commerce Customer Behavior Analytics")
    st.caption("Completed sales only • Profit is a 30% margin scenario proxy because COGS is unavailable")
    try:
        transactions, rfm = load_data()
    except (FileNotFoundError, requests.RequestException, zipfile.BadZipFile, StopIteration) as error:
        st.error("The public dataset could not be prepared for this session.")
        st.caption(f"Details: {error}")
        st.code("python src/data_cleaning.py\npython src/eda.py\nstreamlit run app/app.py")
        st.stop()

    with st.sidebar:
        st.header("Filters")
        dates = st.date_input("Invoice date", value=(transactions["order_date"].min().date(), transactions["order_date"].max().date()))
        regions = st.multiselect("Region", sorted(transactions["region"].unique()), default=sorted(transactions["region"].unique()))
        countries = st.multiselect("Country", sorted(transactions["Country"].unique()), default=sorted(transactions["Country"].unique()))

    filtered = transactions.loc[
        transactions["order_date"].dt.date.between(dates[0], dates[1])
        & transactions["region"].isin(regions)
        & transactions["Country"].isin(countries)
    ].copy()
    if filtered.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    orders = filtered.groupby("InvoiceNo")["revenue"].sum()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Revenue", f"£{filtered['revenue'].sum():,.0f}")
    c2.metric("Orders", f"{orders.size:,}")
    c3.metric("Customers", f"{filtered['CustomerID'].nunique():,}")
    c4.metric("Profit proxy", f"£{filtered['profit_proxy'].sum():,.0f}")
    c5.metric("Average order value", f"£{orders.mean():,.2f}")

    monthly = filtered.groupby("order_month", as_index=False).agg(revenue=("revenue", "sum"), profit_proxy=("profit_proxy", "sum"), orders=("InvoiceNo", "nunique"))
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.line(monthly, x="order_month", y="revenue", markers=True, title="Monthly Sales"), use_container_width=True)
    with right:
        st.plotly_chart(px.line(monthly, x="order_month", y="profit_proxy", markers=True, title="Profit Trend (Proxy)"), use_container_width=True)

    top_products = filtered.groupby("Description", as_index=False)["revenue"].sum().nlargest(10, "revenue").sort_values("revenue")
    region_sales = filtered.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.bar(top_products, x="revenue", y="Description", orientation="h", title="Top Products"), use_container_width=True)
    with right:
        st.plotly_chart(px.bar(region_sales, x="revenue", y="region", orientation="h", title="Sales by Region"), use_container_width=True)

    segment_sales = rfm.groupby("segment", as_index=False)["monetary"].sum().sort_values("monetary")
    category_sales = filtered.groupby("category", as_index=False)["revenue"].sum().nlargest(10, "revenue").sort_values("revenue")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.bar(segment_sales, x="monetary", y="segment", orientation="h", title="Customer Segment Value"), use_container_width=True)
    with right:
        st.plotly_chart(px.bar(category_sales, x="revenue", y="category", orientation="h", title="Category Performance"), use_container_width=True)

    with st.expander("SQL insights"):
        st.markdown("The full 25-query interview pack is available in `sql/01_analysis_queries.sql`.")
        st.dataframe(filtered.groupby("Country", as_index=False).agg(revenue=("revenue", "sum"), orders=("InvoiceNo", "nunique")).sort_values("revenue", ascending=False), use_container_width=True)


if __name__ == "__main__":
    main()
