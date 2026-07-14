"""Create a portable dashboard-preview PNG from the cleaned analytics outputs."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    data = pd.read_csv(ROOT / "data" / "processed" / "clean_transactions.csv",
                       dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"}, low_memory=False)
    rfm = pd.read_csv(ROOT / "data" / "processed" / "customer_rfm.csv", dtype={"CustomerID": "string"})
    output = ROOT / "screenshots" / "powerbi_dashboard_preview.png"
    monthly = data.groupby("order_month", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit_proxy", "sum"))
    products = data.groupby("Description")["revenue"].sum().nlargest(5).sort_values()
    regions = data.groupby("region")["revenue"].sum().sort_values()
    segments = rfm.groupby("segment")["monetary"].sum().sort_values()
    aov = data.groupby("InvoiceNo")["revenue"].sum().mean()

    plt.style.use("seaborn-v0_8-whitegrid")
    fig = plt.figure(figsize=(18, 11), facecolor="#F5F7FA")
    grid = fig.add_gridspec(3, 4, height_ratios=[.45, 1.35, 1.35], hspace=.45, wspace=.45)
    fig.text(.04, .96, "E-Commerce Customer Behavior Analytics", fontsize=23, weight="bold", color="#17365D")
    fig.text(.04, .93, "Transaction performance • Customer segmentation • Geographic analysis", fontsize=10, color="#5B6573")
    kpis = [("Revenue", f"£{data.revenue.sum()/1e6:.2f}M"), ("Orders", f"{data.InvoiceNo.nunique():,}"), ("Customers", f"{data.CustomerID.nunique():,}"), ("AOV", f"£{aov:,.2f}")]
    for i, (name, value) in enumerate(kpis):
        axis = fig.add_subplot(grid[0, i]); axis.set_facecolor("white"); axis.set_xticks([]); axis.set_yticks([])
        for spine in axis.spines.values(): spine.set_visible(False)
        axis.text(.06, .62, name, fontsize=10, color="#5B6573", transform=axis.transAxes)
        axis.text(.06, .2, value, fontsize=19, weight="bold", color="#17365D", transform=axis.transAxes)
    ax1 = fig.add_subplot(grid[1, :2]); ax1.plot(monthly.order_month, monthly.revenue, color="#2E75B6", marker="o", linewidth=2.5)
    ax1.set_title("Monthly Revenue", loc="left", weight="bold"); ax1.tick_params(axis="x", rotation=45); ax1.set_ylabel("Revenue (£)")
    ax2 = fig.add_subplot(grid[1, 2:]); ax2.barh(products.index, products.values, color="#70AD47")
    ax2.set_title("Top 5 Products by Revenue", loc="left", weight="bold"); ax2.set_xlabel("Revenue (£)")
    ax3 = fig.add_subplot(grid[2, :2]); ax3.barh(regions.index, regions.values, color="#ED7D31")
    ax3.set_title("Sales by Region", loc="left", weight="bold"); ax3.set_xlabel("Revenue (£)")
    ax4 = fig.add_subplot(grid[2, 2:]); ax4.barh(segments.index, segments.values, color="#8064A2")
    ax4.set_title("Customer Segment Value", loc="left", weight="bold"); ax4.set_xlabel("Revenue (£)")
    fig.text(.04, .015, "Profit is intentionally excluded from this preview because the source lacks COGS; see the dashboard guide for the documented profit proxy.", fontsize=8, color="#5B6573")
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"Created {output}")


if __name__ == "__main__":
    main()
