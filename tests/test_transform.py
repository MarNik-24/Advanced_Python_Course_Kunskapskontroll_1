# ==========================
# tests/test_transform.py
# ==========================
# Unit tests for src/transform.py
# ==========================

import pandas as pd
from src.transform import json_to_df


def test_json_to_df_returns_dataframe():
    """json_to_df should return a non-empty DataFrame with expected columns."""
    fake_json = {
        "columns": [
            {"code": "ContentsCode", "text": "KPI, fastställda tal", "unit": "Index"},
            {"code": "Tid", "text": "Månad"}
        ],
        "data": [
            {"key": ["000004VU", "2023M07"], "values": ["405.67"]},
            {"key": ["000004VU", "2023M08"], "values": ["405.97"]}
        ]
    }

    df = json_to_df(fake_json)

    # Must be a DataFrame
    assert isinstance(df, pd.DataFrame)

    # Columns must exist
    for col in ["period", "value", "unit", "label"]:
        assert col in df.columns

    # Must contain at least 2 rows
    assert len(df) == 2

    # Values must be floats
    assert all(isinstance(v, float) for v in df["value"])
