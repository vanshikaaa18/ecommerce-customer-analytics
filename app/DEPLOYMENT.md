# Streamlit Community Cloud deployment

1. Create a GitHub repository and push this project (never push `data/raw/` or credentials).
2. The deployed app automatically downloads the public Kaggle source and prepares the analysis data on its first run. For a production system, replace this with a governed warehouse or object store.
3. On [Streamlit Community Cloud](https://share.streamlit.io/), select **New app** and choose the repository, branch, and `app/app.py`.
4. Confirm the Python packages from `requirements.txt`, then deploy.
5. Test the first load, date/region/country filters, all KPI cards, and an empty-filter state.

The app requires `data/processed/clean_transactions.csv` and `data/processed/customer_rfm.csv`. For production, replace local CSV loading with a governed warehouse or object-store connection and put credentials in Streamlit Secrets—not Git.
