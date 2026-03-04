"""
Synthetic e-commerce data generator
Produces realistic CSVs for customers, products, and orders (2 years of data).
"""

import random
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)

OUT = Path("data/raw")
OUT.mkdir(parents=True, exist_ok=True)

# ── Config ────────────────────────────────────────────────────
N_CUSTOMERS = 500
N_ORDERS    = 15_000
START       = date(2023, 1, 1)
END         = date(2024, 12, 31)

# ── Reference data ────────────────────────────────────────────
REGIONS = ["London", "South East", "North West", "Scotland",
           "Yorkshire", "East of England", "West Midlands", "South West"]

SEGMENTS = ["Consumer", "Corporate", "SMB"]

CATEGORIES = {
    "Electronics":     [("Laptop Pro 15",699.99,420), ("USB-C Hub",39.99,12),
                        ("Wireless Mouse",24.99,7),   ("Monitor 27\"",329.99,180),
                        ("Mechanical Keyboard",89.99,32), ("Webcam HD",59.99,22)],
    "Office Supplies": [("Printer Paper A4",8.99,2.50),("Ballpoint Pens x10",4.49,1.20),
                        ("Stapler",11.99,4.00),        ("Sticky Notes 12pk",6.99,2.00),
                        ("Desk Organiser",19.99,7.50)],
    "Furniture":       [("Standing Desk",349.00,180),  ("Ergonomic Chair",279.00,130),
                        ("Bookshelf 5-Tier",89.99,38), ("Monitor Arm",49.99,18),
                        ("Desk Mat XL",34.99,10)],
    "Software":        [("Antivirus 1yr",39.99,10),    ("VPN Licence 1yr",49.99,15),
                        ("Cloud Backup 1yr",29.99,8),  ("Project Mgmt Suite",79.99,20)],
    "Accessories":     [("Cable Tidy Kit",14.99,4),    ("Laptop Stand",34.99,11),
                        ("Phone Stand",12.99,3.50),    ("Power Strip 6-way",22.99,8)],
}

FIRST = ["Emma","James","Olivia","Liam","Sophia","Noah","Isabella","Oliver",
         "Ava","Harry","Mia","George","Amelia","Jack","Charlotte","Ethan",
         "Grace","William","Ella","Henry","Lily","Charlie","Hannah","Thomas"]
LAST  = ["Smith","Jones","Williams","Taylor","Brown","Davies","Evans","Wilson",
         "Thomas","Roberts","Johnson","Walker","White","Hall","Martin","Wood",
         "Clarke","Harris","Lewis","Robinson","Lee","Thompson","Hughes","Moore"]

CHANNELS = ["Organic Search","Paid Search","Email","Direct","Social","Referral"]


# ── Helpers ───────────────────────────────────────────────────
def rand_date(start: date, end: date) -> date:
    # Weight towards Q4 (seasonal boost) and weekdays
    days = (end - start).days
    raw  = start + timedelta(days=int(np.random.triangular(0, days * 0.7, days)))
    return raw


def weighted_discount():
    return random.choices(
        [0.00, 0.05, 0.10, 0.15, 0.20, 0.25],
        weights=[55, 15, 13, 9, 5, 3]
    )[0]


# ── Generate customers ────────────────────────────────────────
def make_customers() -> pd.DataFrame:
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        signup = rand_date(START, END - timedelta(days=60))
        seg    = random.choices(SEGMENTS, weights=[55, 25, 20])[0]
        rows.append({
            "customer_id":    f"C{i:04d}",
            "first_name":     random.choice(FIRST),
            "last_name":      random.choice(LAST),
            "email":          f"user{i}@example.co.uk",
            "region":         random.choice(REGIONS),
            "segment":        seg,
            "channel":        random.choice(CHANNELS),
            "signup_date":    signup.isoformat(),
            "is_active":      random.choices([True, False], weights=[88, 12])[0],
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "customers.csv", index=False)
    print(f"  customers: {len(df):,} rows")
    return df


# ── Generate products ─────────────────────────────────────────
def make_products() -> pd.DataFrame:
    rows = []
    pid  = 1
    for cat, items in CATEGORIES.items():
        for name, price, cost in items:
            rows.append({
                "product_id":   f"P{pid:03d}",
                "product_name": name,
                "category":     cat,
                "unit_cost":    cost,
                "unit_price":   price,
                "margin_pct":   round((price - cost) / price, 4),
            })
            pid += 1
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "products.csv", index=False)
    print(f"  products:  {len(df):,} rows")
    return df


# ── Generate orders ───────────────────────────────────────────
def make_orders(customers: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    # Power-law customer distribution: some customers order much more
    cust_ids = customers["customer_id"].tolist()
    weights  = np.random.pareto(1.5, len(cust_ids)) + 1
    weights  = weights / weights.sum()

    prod_ids   = products["product_id"].tolist()
    prod_price = dict(zip(products["product_id"], products["unit_price"]))
    prod_cost  = dict(zip(products["product_id"], products["unit_cost"]))
    # Electronics/Furniture ordered less, consumables more
    prod_w     = []
    for _, row in products.iterrows():
        w = {"Electronics": 1.5, "Office Supplies": 3.5, "Furniture": 0.8,
             "Software": 1.2, "Accessories": 2.0}.get(row["category"], 1)
        prod_w.append(w)
    prod_w = np.array(prod_w) / sum(prod_w)

    rows = []
    for i in range(1, N_ORDERS + 1):
        cust = np.random.choice(cust_ids, p=weights)
        prod = np.random.choice(prod_ids, p=prod_w)
        qty  = random.choices([1, 2, 3, 4, 5], weights=[62, 22, 9, 5, 2])[0]
        disc = weighted_discount()
        price = prod_price[prod]
        cost  = prod_cost[prod]
        gross = round(price * qty, 2)
        disc_amt = round(gross * disc, 2)
        net   = round(gross - disc_amt, 2)
        rows.append({
            "order_id":       f"ORD{i:07d}",
            "customer_id":    cust,
            "product_id":     prod,
            "order_date":     rand_date(START, END).isoformat(),
            "quantity":       qty,
            "unit_price":     price,
            "unit_cost":      cost,
            "discount_pct":   disc,
            "gross_revenue":  gross,
            "discount_amount":disc_amt,
            "net_revenue":    net,
            "cogs":           round(cost * qty, 2),
            "gross_profit":   round(net - cost * qty, 2),
            "status":         random.choices(
                                ["completed","completed","completed","returned","cancelled"],
                                weights=[88, 0, 0, 7, 5])[0],
        })

    df = pd.DataFrame(rows)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df = df.sort_values("order_date").reset_index(drop=True)
    df["order_date"] = df["order_date"].dt.date.astype(str)
    df.to_csv(OUT / "orders.csv", index=False)
    print(f"  orders:    {len(df):,} rows")
    return df


if __name__ == "__main__":
    print("Generating synthetic e-commerce data...")
    c = make_customers()
    p = make_products()
    make_orders(c, p)
    print("Done — files written to data/raw/")
