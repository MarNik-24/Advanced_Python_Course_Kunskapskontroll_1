# ==========================
# db.py
# ==========================
# This module is responsible for saving data into SQLite.
# It creates the table if missing and inserts or updates rows (UPSERT).
#
# Update: Added optional db_path argument so we can point to a temporary
# database during testing (instead of always writing to the real one).
# ==========================

import logging
import sqlite3
from typing import Optional
import pandas as pd
from .config import DB_PATH, TABLE_NAME


logger = logging.getLogger(__name__)


def _ensure_table(con: sqlite3.Connection):
    """
    Make sure the target table exists.
    If not, create it with the correct schema.
    """
    con.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            period TEXT PRIMARY KEY,   -- Month (e.g. '2023M07')
            value REAL NOT NULL,       -- KPI value
            unit TEXT,                 -- Measurement unit (e.g. 'Index')
            label TEXT,                -- Human-friendly name (e.g. 'KPI, fastställda tal')
            updated_at TEXT            -- Timestamp of last update
        )
    """)
    con.commit()


def upsert_dataframe(df: pd.DataFrame, db_path: Optional[str] = None) -> None:
    """
    Insert or update rows from a DataFrame into SQLite.

    Args:
        df      : DataFrame with columns (period, value, unit, label)
        db_path : Optional custom database file path (used in tests).
                  If None, use the default DB_PATH from config.py.

    Behavior:
      - If the period already exists → update it.
      - If the period is new → insert it.
      - This makes the function idempotent (safe to run many times).
    """
    path = db_path or DB_PATH  # Use test DB if provided, otherwise default DB

    logger.info("Upserting %d rows into table '%s'...", len(df), TABLE_NAME)
    con = sqlite3.connect(path)
    try:
        _ensure_table(con)  # Create table if missing

        # Prepare UPSERT SQL (ON CONFLICT handles updates)
        con.executemany(
            f"""
            INSERT INTO {TABLE_NAME} (period, value, unit, label, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'))
            ON CONFLICT(period) DO UPDATE SET
                value=excluded.value,
                unit=excluded.unit,
                label=excluded.label,
                updated_at=datetime('now')
            """,
            [
                (row["period"], float(row["value"]), row.get("unit"), row.get("label"))
                for _, row in df.iterrows()
            ],
        )

        con.commit()
        logger.info("Upsert completed successfully.")
    finally:
        con.close()

