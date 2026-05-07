# E-commerce Analytics Dashboard

![Analytics Tests](https://github.com/Djones-qa/ecommerce-analytics-dashboard/actions/workflows/analytics-tests.yml/badge.svg)

Interactive analytics dashboard built with **Plotly Dash** — visualising 5,000 synthetic e-commerce orders across revenue trends, product performance, customer segmentation, and regional sales.

## Live Dashboard

Run locally and open [http://localhost:8050](http://localhost:8050)

![Dashboard Preview](https://img.shields.io/badge/Dashboard-Plotly%20Dash-blue?style=flat&logo=plotly)

## Features

| Panel | Description |
|---|---|
| KPI Cards | Total revenue, profit, orders, customers, AOV, margin |
| Monthly Trend | Area chart — revenue / profit / orders over time |
| Category Breakdown | Horizontal bar — 8 product categories |
| Regional Split | Donut chart — 5 sales regions |
| Customer Segments | Bar chart — New, Returning, Loyal, At-Risk, Churned |
| Top 10 Products | Bar chart — by revenue, profit, or units sold |

All charts update dynamically via a single **Metric** dropdown (Revenue / Profit / Orders).

## Tech Stack

- **Dashboard**: Plotly Dash 2.x, Plotly 5.x
- **Data**: Python, Pandas, NumPy, SQLite
- **Testing**: Pytest, 45 tests across data generation, queries, KPIs, and integrity
- **CI/CD**: GitHub Actions

## Quick Start

`ash
git clone https://github.com/Djones-qa/ecommerce-analytics-dashboard.git
cd ecommerce-analytics-dashboard
pip install -r requirements.txt
python src/generate_data.py   # creates data/ecommerce.db
python src/app.py             # starts dashboard at http://localhost:8050
`

## Run Tests

`ash
pytest tests/ -v
`

## Project Structure

`
ecommerce-analytics-dashboard/
├── src/
│   ├── app.py            # Plotly Dash dashboard
│   ├── generate_data.py  # Synthetic data generator (SQLite)
│   └── queries.py        # SQL query helpers
├── tests/
│   └── test_analytics.py # 45 pytest tests
├── data/                 # SQLite database (generated)
├── .github/workflows/    # GitHub Actions CI
├── requirements.txt
└── README.md
`

## Dataset

Synthetic data generated with fixed seed for reproducibility:

- **5,000 orders** across 2023–2025
- **800 customers** across 5 regions and 5 segments
- **62 products** across 8 categories
- Realistic pricing, discounts, and profit margins

## Analytics Covered

- Monthly revenue and profit trends
- Category and product performance
- Regional sales distribution
- Customer segment analysis (RFM-style)
- Profit margin and average order value KPIs