
# Retail Performance Executive Dashboard (Streamlit Portfolio Project)

This repository contains a Streamlit app that demonstrates an executive-style
retail performance dashboard built on **fully synthetic demo data**.
It is designed as a portfolio piece to showcase skills in:

- Data modeling & aggregation
- KPI definition and executive reporting
- Interactive dashboards with filters
- Python, Pandas, Plotly, and Streamlit
- Deployment to Streamlit Community Cloud

## Apps Included

### 1. `app_replica.py` – Executive Summary Replica

This app roughly mirrors the layout of a static "Executive Summary" dashboard:
- Device-type KPI cards (% to target)
- Top-level KPIs for units and revenue
- Weekly trends (area and line charts)
- Goal vs. actual style bar charts by region and store tier

It is ideal if you want to show how a static PDF/PowerPoint-style dashboard
can be translated into an interactive web app.

### 2. `app_modern.py` – Modern, Portfolio-Optimized Dashboard

This app presents the same underlying data in a cleaner, modern, multi-tab layout:
- Overview tab with key KPIs and weekly trend charts
- Device Mix tab with performance by device type
- Region & Tier tab with geographic / hierarchy performance
- Raw Data tab with a downloadable table

It's better suited for UpWork, LinkedIn, and GitHub portfolio use.

## Project Structure

```text
streamlit_dashboard_portfolio/
├── app_replica.py
├── app_modern.py
├── requirements.txt
├── README.md
└── data/
    └── sample_sales_data.csv
```

## Running Locally

1. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run one of the apps:

   ```bash
   streamlit run app_modern.py
   # or
   streamlit run app_replica.py
   ```

## Deploying to Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Go to https://share.streamlit.io and connect your GitHub account.
3. Select the repository and choose which file to run (`app_modern.py` is recommended).
4. Deploy and use the generated URL in your UpWork portfolio, proposals, or LinkedIn.

## Notes

- All data is fully synthetic and safe to show publicly.
- You can easily swap in your own CSV and adjust the aggregations in the apps
  to match a real-world client or project.
- For UpWork, you may wish to include screenshots and the Streamlit Cloud URL
  directly in your profile or as portfolio items.
