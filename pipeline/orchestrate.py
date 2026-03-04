"""
Pipeline orchestrator — runs the full ELT sequence with timing and logging.

  python -m pipeline.orchestrate
"""

import logging
import time
from datetime import datetime
from pathlib import Path

from pipeline.extract   import extract_all
from pipeline.load      import load_all
from pipeline.transform import run_all_models
from generate_data      import make_customers, make_products, make_orders

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

BANNER = "=" * 60


def run() -> None:
    start = time.perf_counter()
    log.info(BANNER)
    log.info("E-Commerce Analytics Pipeline  |  %s", datetime.now().strftime("%Y-%m-%d %H:%M"))
    log.info(BANNER)

    # ── 0. Generate source data if missing ────────────────────
    raw = Path("data/raw")
    if not all((raw / f"{n}.csv").exists() for n in ("customers", "products", "orders")):
        log.info("SOURCE   generating synthetic data...")
        c = make_customers()
        p = make_products()
        make_orders(c, p)

    # ── 1. Extract ─────────────────────────────────────────────
    log.info("─── EXTRACT " + "─" * 48)
    sources = extract_all()

    # ── 2. Load (raw staging into DuckDB) ──────────────────────
    log.info("─── LOAD " + "─" * 51)
    conn = load_all(sources)

    # ── 3. Transform (SQL models) ──────────────────────────────
    log.info("─── TRANSFORM " + "─" * 46)
    run_all_models(conn)

    conn.close()

    elapsed = time.perf_counter() - start
    log.info(BANNER)
    log.info("Pipeline complete  |  %.2fs", elapsed)
    log.info(BANNER)


if __name__ == "__main__":
    run()
