# ==========================
# tests/test_db.py
# ==========================
# Unit tests for src/db.py
# ==========================

import os
import sqlite3
import pandas as pd
from src import db


def test_upsert_and_readback(tmp_path):
    """Insert a small DataFrame into a temp DB and check it can be read back."""

    # Temporary database file
    test_db = tmp_path / "test.sqlite"

    # Tiny DataFrame
    df = pd.DataFrame([
        {"period": "2023M07", "value": 405.67, "unit": "Index", "label": "KPI, fastställda tal"},
        {"period": "2023M08", "value": 405.97, "unit": "Index", "label": "KPI, fastställda tal"},
    ])

    # Run upsert
    db.upsert_dataframe(df, str(test_db))

    # Read back directly with sqlite3
    con = sqlite3.connect(test_db)
    rows = con.execute("SELECT period, value FROM kpi_monthly ORDER BY period").fetchall()
    con.close()

    # Assert rows were inserted correctly
    assert rows == [("2023M07", 405.67), ("2023M08", 405.97)]
