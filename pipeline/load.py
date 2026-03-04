"""
Load layer — lands raw DataFrames into DuckDB as staging tables.
ELT pattern: load first, transform in-database using SQL.
"""

import logging
from pathlib import Path
import duckdb
import pandas as pd

log = logging.getLogger(__name__)

DB_PATH = Path("warehouse.duckdb")


def get_connection() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(DB_PATH))


def load_raw(name: str, df: pd.DataFrame, conn: duckdb.DuckDBPyConnection) -> None:
    """Write a DataFrame to the raw schema — full replace on each run."""
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    table = f"raw.{name}"
    conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.execute(f"CREATE TABLE {table} AS SELECT * FROM df")
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    log.info("LOAD     %-20s  %6d rows  →  %s", table, count, DB_PATH)


def load_all(sources: dict[str, pd.DataFrame]) -> duckdb.DuckDBPyConnection:
    conn = get_connection()
    for name, df in sources.items():
        load_raw(name, df, conn)
    return conn
