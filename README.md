# End-to-End E-Commerce Analytics Pipeline

A full **ELT data pipeline** for e-commerce analytics — from raw source files through a layered DuckDB warehouse to machine learning notebooks for customer segmentation and revenue forecasting.

Built to demonstrate production data engineering patterns: schema validation on extract, ELT (load-then-transform) rather than ETL, SQL model layering, and applied ML on top of a clean warehouse.

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌────────────────────────────────────┐
│   EXTRACT    │────▶│     LOAD     │────▶│           TRANSFORM (SQL)          │
│              │     │              │     │                                    │
│ customers.csv│     │  DuckDB      │     │  staging/      intermediate/  marts/
│ products.csv │     │  raw schema  │     │  stg_customers int_enriched   daily_revenue
│ orders.csv   │     │  (raw layer) │     │  stg_products               customer_ltv
└──────────────┘     └──────────────┘     │  stg_orders                 product_perf
       ▲                                  └──────────────┬───────────────────────┘
       │                                                 │
  generate_data.py                                       ▼
  (synthetic data)                        ┌──────────────────────────┐
                                          │      NOTEBOOKS           │
                                          │  01_eda.ipynb            │
                                          │  02_customer_segmentation│
                                          │  03_revenue_forecasting  │
                                          └──────────────────────────┘
```

## Stack

| Layer | Tool | Why |
|---|---|---|
| Warehouse | **DuckDB** | Serverless, columnar, SQL-native — no infra overhead |
| Transform | **SQL models** | dbt-inspired layering: staging → intermediate → marts |
| Orchestration | **Python** | Typed, logged, dependency-ordered model execution |
| EDA | **pandas + matplotlib** | Full exploratory analysis with dark-theme charts |
| Segmentation | **scikit-learn KMeans** | RFM features + elbow/silhouette cluster selection |
| Forecasting | **Gradient Boosting** | Lag + calendar features, MAPE-evaluated, 30-day forward |

## SQL Model Layers

```
models/
├── staging/                    ← Type casting, null handling, normalisation
│   ├── stg_customers.sql
│   ├── stg_products.sql
│   └── stg_orders.sql
│
├── intermediate/               ← Joins across domains
│   └── int_order_items_enriched.sql
│
└── marts/                      ← Business-ready aggregations
    ├── mart_daily_revenue.sql  ← Time series with 7d/28d rolling averages
    ├── mart_customer_ltv.sql   ← RFM scoring + rule-based segmentation
    └── mart_product_performance.sql ← Rankings, revenue share, margins
```

## Notebooks

| Notebook | Content |
|---|---|
| [`01_eda.ipynb`](notebooks/01_eda.ipynb) | Revenue trends, category splits, customer behaviour, day-of-week patterns |
| [`02_customer_segmentation.ipynb`](notebooks/02_customer_segmentation.ipynb) | RFM features → K-Means clustering → PCA visualisation → cluster profiles |
| [`03_revenue_forecasting.ipynb`](notebooks/03_revenue_forecasting.ipynb) | Lag + calendar feature engineering → Gradient Boosting → 30-day forecast |

## Quickstart

```bash
git clone https://github.com/notmudge/end-to-end-ecommerce-analytics.git
cd end-to-end-ecommerce-analytics

pip install -r requirements.txt

# Run the full ELT pipeline (generates data → loads → transforms)
python -m pipeline.orchestrate

# Open notebooks
jupyter notebook notebooks/
```

**Pipeline output:**
```
10:23:41  INFO     ════════════════════════════════════════════════════════════
10:23:41  INFO     E-Commerce Analytics Pipeline  |  2024-01-15 10:23
10:23:41  INFO     ─── EXTRACT ────────────────────────────────────────────────
10:23:41  INFO     EXTRACT  customers      500 rows  9 cols
10:23:41  INFO     EXTRACT  products        26 rows  6 cols
10:23:41  INFO     EXTRACT  orders       15000 rows  13 cols
10:23:41  INFO     ─── LOAD ───────────────────────────────────────────────────
10:23:41  INFO     LOAD     raw.customers            500 rows  →  warehouse.duckdb
10:23:41  INFO     LOAD     raw.products              26 rows  →  warehouse.duckdb
10:23:41  INFO     LOAD     raw.orders             15000 rows  →  warehouse.duckdb
10:23:41  INFO     ─── TRANSFORM ──────────────────────────────────────────────
10:23:41  INFO     TRANSFORM  staging.stg_customers              500 rows
10:23:41  INFO     TRANSFORM  staging.stg_products                26 rows
10:23:41  INFO     TRANSFORM  staging.stg_orders              14880 rows
10:23:42  INFO     TRANSFORM  intermediate.int_order_items_enriched  14880 rows
10:23:42  INFO     TRANSFORM  marts.mart_daily_revenue             681 rows
10:23:42  INFO     TRANSFORM  marts.mart_customer_ltv              487 rows
10:23:42  INFO     TRANSFORM  marts.mart_product_performance        26 rows
10:23:42  INFO     Pipeline complete  |  1.24s
```

## Key Design Decisions

**ELT not ETL** — Raw data lands in DuckDB untransformed first. All business logic lives in SQL models, making it auditable, versionable, and rerunnable without touching source files.

**Layered SQL models** — Staging handles type safety and nulls. Intermediate handles joins. Marts handle aggregations and business metrics. No layer knows about layers above it.

**DuckDB as warehouse** — Columnar storage with full SQL support, zero server setup. Runs in-process, making it ideal for local development and reproducible demos.

**RFM + ML segmentation** — Rule-based RFM segments give business-readable labels; K-Means adds data-driven groupings. Both live in the same mart so you can compare them directly.

---

*Built by [Alex Mudge](https://github.com/notmudge) · Oxford*
