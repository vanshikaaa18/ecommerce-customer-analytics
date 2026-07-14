"""Generate EDA charts and an evidence-based business insight report.

Run after data_cleaning.py: python src/eda.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
CHARTS = ROOT / "reports" / "charts"
INTERACTIVE = ROOT / "reports" / "interactive"

PALETTE = ["#1F4E78", "#2E75B6", "#70AD47", "#ED7D31", "#A5A5A5"]


def save_bar(series: pd.Series, title: str, y_label: str, filename: str, horizontal: bool = False) -> None:
    """Save an accessible, consistently styled categorical chart."""
    fig, ax = plt.subplots(figsize=(11, 6))
    values = series.sort_values() if horizontal else series
    values.plot(kind="barh" if horizontal else "bar", ax=ax, color=PALETTE[0])
    ax.set_title(title, weight="bold", loc="left")
    ax.set_ylabel("" if horizontal else y_label)
    ax.set_xlabel(y_label if horizontal else "")
    ax.grid(axis="x" if horizontal else "y", alpha=0.2)
    sns.despine()
    fig.tight_layout()
    fig.savefig(CHARTS / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_insights(df: pd.DataFrame, rfm: pd.DataFrame) -> None:
    """Create 20 data-driven statements after the dataset is available."""
    orders = df.groupby("InvoiceNo")["revenue"].sum()
    monthly = df.groupby("order_month").agg(revenue=("revenue", "sum"), customers=("CustomerID", "nunique"), orders=("InvoiceNo", "nunique"))
    countries = df.groupby("Country")["revenue"].sum().sort_values(ascending=False)
    products = df.groupby("Description")["revenue"].sum().sort_values(ascending=False)
    regions = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    repeat = (rfm["frequency"] >= 2).mean()
    top_country_share = countries.iloc[0] / df["revenue"].sum()
    top_product_share = products.iloc[0] / df["revenue"].sum()
    top_region_share = regions.iloc[0] / df["revenue"].sum()
    monthly_change = monthly["revenue"].pct_change().dropna()
    best_month, worst_month = monthly["revenue"].idxmax(), monthly["revenue"].idxmin()
    segment_revenue = rfm.groupby("segment")["monetary"].sum().sort_values(ascending=False)
    top_segment = segment_revenue.index[0]
    line = [
        f"Revenue totals £{df['revenue'].sum():,.0f} across {orders.size:,} completed orders.",
        f"Average order value is £{orders.mean():,.2f}; use this as the baseline for basket-growth initiatives.",
        f"The highest-revenue month is {best_month} (£{monthly.loc[best_month, 'revenue']:,.0f}).",
        f"The lowest-revenue month is {worst_month} (£{monthly.loc[worst_month, 'revenue']:,.0f}).",
        f"The largest month-on-month revenue movement is {monthly_change.abs().max():.1%}; investigate seasonality and campaigns around this period.",
        f"{countries.index[0]} is the top country and contributes {top_country_share:.1%} of revenue.",
        f"{regions.index[0]} is the leading region with {top_region_share:.1%} of revenue.",
        f"The top product, {products.index[0]}, contributes {top_product_share:.1%} of revenue.",
        f"{rfm['CustomerID'].nunique():,} identifiable customers account for customer-level analysis.",
        f"Repeat customers represent {repeat:.1%} of identified customers.",
        f"The largest RFM revenue segment is {top_segment} (£{segment_revenue.iloc[0]:,.0f}).",
        f"Champions contribute £{segment_revenue.get('Champions', 0):,.0f}; protect this group with VIP treatment.",
        f"At-risk customers contribute £{segment_revenue.get('At Risk', 0):,.0f}; target them with a measured win-back campaign.",
        f"New Customers contribute £{segment_revenue.get('New Customers', 0):,.0f}; onboarding can improve second-order conversion.",
        f"{df['is_revenue_outlier'].mean():.1%} of transaction lines are high-value outliers; validate them before exclusion from executive reporting.",
        f"{df['CustomerID'].isna().mean():.1%} of valid sale rows lack a customer ID, limiting retention measurement.",
        f"The top 10 products generate £{products.head(10).sum():,.0f}, indicating the degree of product concentration.",
        f"The top 3 countries generate {countries.head(3).sum() / countries.sum():.1%} of revenue, creating geographic concentration risk.",
        f"Average monthly active customers are {monthly['customers'].mean():,.0f}.",
        f"Average monthly orders are {monthly['orders'].mean():,.0f}; compare this with active customers to monitor purchase frequency.",
    ]
    report = "# Business insights\n\nThese statements are generated from the cleaned dataset; profit references use the documented 30% proxy, not actual COGS.\n\n" + "\n".join(f"{i+1}. {item}" for i, item in enumerate(line)) + "\n"
    (ROOT / "reports" / "business_insights.md").write_text(report, encoding="utf-8")


def main() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    INTERACTIVE.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    df = pd.read_csv(DATA / "clean_transactions.csv", parse_dates=["InvoiceDate", "order_date"],
                     dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"}, low_memory=False)
    rfm = pd.read_csv(DATA / "customer_rfm.csv", dtype={"CustomerID": "string"})

    monthly = df.groupby("order_month", as_index=False).agg(revenue=("revenue", "sum"), orders=("InvoiceNo", "nunique"), customers=("CustomerID", "nunique"), profit_proxy=("profit_proxy", "sum"))
    top_products = df.groupby("Description")["revenue"].sum().nlargest(10)
    categories = df.assign(category=df["StockCode"].str.extract(r"(^[A-Za-z]+)", expand=False).fillna("General Merchandise")).groupby("category")["revenue"].sum().nlargest(10)
    region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    segments = rfm.groupby("segment")["monetary"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(monthly["order_month"], monthly["revenue"], color=PALETTE[0], marker="o")
    ax.set(title="Monthly Revenue", ylabel="Revenue (£)", xlabel="Month")
    ax.tick_params(axis="x", rotation=45); ax.grid(alpha=.2); fig.tight_layout()
    fig.savefig(CHARTS / "monthly_sales.png", dpi=180); plt.close(fig)
    save_bar(top_products, "Top 10 Products by Revenue", "Revenue (£)", "top_products.png", horizontal=True)
    save_bar(categories, "Best Product Categories by Revenue", "Revenue (£)", "category_performance.png", horizontal=True)
    save_bar(region, "Revenue by Region", "Revenue (£)", "region_analysis.png", horizontal=True)
    save_bar(segments, "Customer Segment Revenue", "Revenue (£)", "customer_segments.png", horizontal=True)

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(monthly["order_month"], monthly["customers"], color=PALETTE[2], marker="o")
    ax.set(title="Monthly Active Customer Growth", ylabel="Identified customers", xlabel="Month")
    ax.tick_params(axis="x", rotation=45); ax.grid(alpha=.2); fig.tight_layout()
    fig.savefig(CHARTS / "customer_growth.png", dpi=180); plt.close(fig)

    repeat = rfm.assign(customer_type=rfm["frequency"].ge(2).map({True: "Repeat", False: "One-time"})).groupby("customer_type").size()
    save_bar(repeat, "Repeat vs One-time Customers", "Customers", "repeat_customers.png")

    fig = px.line(monthly, x="order_month", y=["revenue", "profit_proxy"], markers=True, title="Monthly Revenue and Profit Proxy")
    fig.update_layout(template="plotly_white", xaxis_title="Month", yaxis_title="£")
    fig.write_html(INTERACTIVE / "monthly_revenue.html", include_plotlyjs="cdn")
    px.bar(top_products.sort_values(), orientation="h", title="Top Products by Revenue", labels={"value": "Revenue (£)", "Description": "Product"}).update_layout(template="plotly_white").write_html(INTERACTIVE / "top_products.html", include_plotlyjs="cdn")
    px.scatter(rfm, x="frequency", y="monetary", color="segment", hover_data=["CustomerID", "recency_days"], title="Customer Value and Purchase Frequency").update_layout(template="plotly_white").write_html(INTERACTIVE / "customer_segments.html", include_plotlyjs="cdn")
    write_insights(df, rfm)


if __name__ == "__main__":
    main()
