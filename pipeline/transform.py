"""
Transform layer — executes SQL model files against DuckDB in dependency order.
Mirrors dbt-style layered transformations: staging → intermediate → marts.
"""

import logging
import re
from pathlib import Path
import duckdb

log = logging.getLogger(__name__)

MODELS_DIR = Path("models")

LAYERS = [
    ("staging",      "stg"),
    ("intermediate", "int"),
    ("marts",        "mart"),
]


def _read_sql(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_model(path: Path, conn: duckdb.DuckDBPyConnection) -> None:
    schema = path.parent.name
    name   = path.stem
    table  = f"{schema}.{name}"
    sql    = _read_sql(path)

    conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    conn.execute(f"DROP VIEW IF EXISTS {table}")
    conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.execute(f"CREATE TABLE {table} AS (\n{sql}\n)")

    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    log.info("TRANSFORM  %-35s  %6d rows", table, count)


def run_all_models(conn: duckdb.DuckDBPyConnection) -> None:
    for layer, _ in LAYERS:
        layer_path = MODELS_DIR / layer
        if not layer_path.exists():
            continue
        for sql_file in sorted(layer_path.glob("*.sql")):
            run_model(sql_file, conn)
