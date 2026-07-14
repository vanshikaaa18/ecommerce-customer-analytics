# E-Commerce Customer Behavior Analytics

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Power%20BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)

An end-to-end analytics project that turns e-commerce transactions into customer, product, and regional performance insights. It is designed as a portfolio-quality case study for a junior Data Analyst role, using a documented, reproducible workflow from raw data to dashboard.

## Dataset

**Source:** [Online Retail dataset on Kaggle](https://www.kaggle.com/datasets/carrie1/ecommerce-data)

The dataset contains UK-based online retailer transactions from December 2010 to December 2011. It is well suited because it includes order IDs, products, quantities, prices, invoice dates, customer identifiers, and countries—enough detail for sales trends, customer retention, RFM segmentation, basket-value analysis, and SQL window-function exercises.

> Download `data.csv` manually from Kaggle and place it at `data/raw/online_retail.csv`. Kaggle access may require signing in and accepting the dataset terms. The raw file is intentionally excluded from Git because of source licensing and repository size.

## Business problem

An e-commerce leadership team needs a reliable view of revenue drivers and customer behavior. The analysis answers: which products, markets, and customer groups generate value; how sales and profit evolve; and where retention or merchandising actions can improve performance.

### Stakeholders

- Head of E-commerce: revenue and growth decisions
- Marketing Manager: retention and customer-segment targeting
- Category/Product Manager: product and category assortment choices
- Regional Sales Lead: country-level performance
- Finance: revenue, margin proxy, and order-value monitoring

### Core KPIs

| KPI | Definition |
|---|---|
| Revenue | Sum of `Quantity × UnitPrice` for valid sales |
| Orders | Distinct non-cancelled invoice numbers |
| Customers | Distinct identified customers who placed a valid order |
| Profit (proxy) | Revenue × assumed gross-margin rate; replace with actual cost data when available |
| Average Order Value | Revenue / distinct orders |
| Repeat Customer Rate | Customers with 2+ orders / all purchasing customers |

### Expected outcomes

- Identify high-value products, categories, and regions.
- Reveal monthly revenue patterns and changes in active customers.
- Separate loyal, at-risk, and new customers using RFM analysis.
- Produce reproducible Python, SQL, Power BI, and Streamlit deliverables.

## Architecture

```text
Kaggle raw transactions
        ↓
Python cleaning + quality checks
        ↓
Processed transaction & customer datasets ──→ SQLite SQL analysis
        ↓                                      ↓
EDA charts / business-insight report ←── Power BI / Streamlit dashboard
```

## Repository structure

```text
Ecommerce-Customer-Analytics/
├── data/                 # Raw (local only) and processed datasets
├── sql/                  # SQLite schema and 25 progressively harder queries
├── notebooks/            # Optional exploratory notebook
├── dashboard/            # Power BI build guide and measures
├── app/                  # Streamlit application
├── screenshots/          # Dashboard screenshots for this README
├── reports/              # Data-quality, insights, and recommendations reports
├── README.md
├── requirements.txt
└── .gitignore
```

## Planned deliverables

1. Data acquisition and cleaning pipeline
2. Exploratory analysis with static and interactive charts
3. Twenty-five annotated SQL queries
4. Power BI specification, data model, and DAX measures
5. Streamlit dashboard and deployment instructions
6. Business insights, recommendations, resume material, and interview preparation

## Quick start (once the project is complete)

```powershell
cd Ecommerce-Customer-Analytics
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src\data_cleaning.py
python src\eda.py
python src\load_sqlite.py
streamlit run app\app.py
```

## Step-by-step workflow

1. Download the source dataset and place it in `data/raw/` as described above.
2. Run `src/data_cleaning.py` to produce cleaned transactions, customer RFM data, and an auditable quality log.
3. Run `src/eda.py` to create matplotlib PNG charts, Plotly HTML charts, and 20 data-driven business insights in `reports/`.
4. Run `src/load_sqlite.py`, then execute the annotated queries in `sql/01_analysis_queries.sql` using SQLite DB Browser, VS Code, or another SQLite client.
5. Build the Power BI page using [the dashboard guide](dashboard/POWER_BI_GUIDE.md), export it as a PNG, and store it in `screenshots/`.
6. Launch the Streamlit app locally or follow [the deployment guide](app/DEPLOYMENT.md).

## Findings and recommendations

The pipeline generates exact results after the data is downloaded. The analytical interpretation and action framework are documented in:

- [Business insights](reports/business_insights.md) *(generated by `src/eda.py`)*
- [Recommendations](reports/recommendations.md)
- [Data cleaning log](reports/data_cleaning_log.md) *(generated by `src/data_cleaning.py`)*
- [Interview preparation](reports/interview_preparation.md)
- [Resume and LinkedIn material](reports/career_materials.md)

## Dashboard preview

![Data-backed dashboard preview](screenshots/powerbi_dashboard_preview.png)

The preview is generated from the cleaned data. The Power BI field mapping and measures are provided in the dashboard guide so the same page can be recreated as a `.pbix` report.

## License and attribution

The source dataset remains subject to its Kaggle license and terms. This repository contains analysis code and derived, reproducible outputs only.
