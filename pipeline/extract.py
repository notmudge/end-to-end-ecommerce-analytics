"""
Extract layer — reads raw source files and validates schemas before loading.
"""

import logging
from pathlib import Path
import pandas as pd

log = logging.getLogger(__name__)

RAW = Path("data/raw")

SCHEMAS = {
    "customers": ["customer_id","first_name","last_name","email",
                  "region","segment","channel","signup_date","is_active"],
    "products":  ["product_id","product_name","category",
                  "unit_cost","unit_price","margin_pct"],
    "orders":    ["order_id","customer_id","product_id","order_date",
                  "quantity","unit_price","unit_cost","discount_pct",
                  "gross_revenue","discount_amount","net_revenue",
                  "cogs","gross_profit","status"],
}


def extract(name: str) -> pd.DataFrame:
    path = RAW / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")

    df = pd.read_csv(path)

    # Schema validation
    missing = set(SCHEMAS[name]) - set(df.columns)
    if missing:
        raise ValueError(f"[{name}] Missing columns: {missing}")

    # Null checks on primary keys
    pk = f"{name[:-1]}_id" if name != "orders" else "order_id"
    nulls = df[pk].isna().sum()
    if nulls:
        log.warning("[%s] %d null primary keys — dropping", name, nulls)
        df = df.dropna(subset=[pk])

    dupes = df[pk].duplicated().sum()
    if dupes:
        log.warning("[%s] %d duplicate PKs — keeping first", name, dupes)
        df = df.drop_duplicates(subset=[pk], keep="first")

    log.info("EXTRACT  %-12s  %6d rows  %d cols", name, len(df), len(df.columns))
    return df


def extract_all() -> dict[str, pd.DataFrame]:
    return {name: extract(name) for name in SCHEMAS}
