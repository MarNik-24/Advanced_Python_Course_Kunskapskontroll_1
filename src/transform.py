# ==========================
# transform.py
# ==========================
# This module is responsible for TRANSFORMING the raw JSON data from SCB into a clean and structured pandas DataFrame.
#
# Why?
# The JSON we get from SCB is complex: it contains metadata, codes, nested lists of values, and sometimes missing data (like "." or null).
# A DataFrame (rows & columns) is much easier to work with for analysis, saving to database, or plotting later.
#
# Output:
#   A tidy DataFrame with 4 columns:
#     - period : e.g. "2023M07"
#     - value  : e.g. 389.23 (float)
#     - unit   : e.g. "Index"
#     - label  : e.g. "KPI, fastställda tal"
#
# This DataFrame will later be saved to the database (db.py).
# ==========================

import pandas as pd  # to create and work with DataFrames 
from typing import Dict # Used in type hints to indicate that a function argument or return value should be a dictionary


# ------------------------------------------------
# Convert SCB JSON to DataFrame
# ------------------------------------------------
def json_to_df(scb_json: Dict) -> pd.DataFrame:
    """
    Transform the raw SCB JSON into a pandas DataFrame.

    Arguments:
      scb_json -> Dictionary (parsed JSON) from SCB API response.

    Returns:
      A pandas DataFrame with columns: period, value, unit, label.
    """

    # --------------------------
    # 1. Extract the "data" rows
    # --------------------------
    # SCB JSON typically looks like:
    # {
    #   "columns": [...],
    #   "comments": [...],
    #   "data": [
    #       {"key": ["000004VU", "2023M07"], "values": ["389.23"]},
    #       {"key": ["000004VU", "2023M08"], "values": ["390.11"]}
    #   ]
    # }
    data_rows = scb_json.get("data", [])

    # --------------------------
    # 2. Extract metadata (unit, label)
    # --------------------------
    columns_meta = scb_json.get("columns", [])
    unit = None
    label = None

    # Find where ContentsCode is described (that’s the KPI variable)
    for col in columns_meta:
        if col.get("code") == "ContentsCode":
            label = col.get("text")   # e.g. "KPI, fastställda tal"
            unit = col.get("unit")   # e.g. "Index"

    # Fallback values in case SCB response does not include them
    if unit is None:
        unit = "Index"  # KPI values are expressed as index
    if label is None:
        label = "KPI, fastställda tal"

    # --------------------------
    # 3. Build rows for DataFrame
    # --------------------------
    rows = []
    for row in data_rows:
        # "key" contains identifiers (variable code and period)
        key = row.get("key", [])
        # "values" contains the actual number as a string
        values = row.get("values", [])

        # Skip if value is missing or invalid (".", None, etc.)
        if not values or values[0] in (None, ".", ".."):
            continue

        # Last item in key is the period (e.g. "2023M07")
        period = key[-1]

        # Try to convert the value into a float
        try:
            val = float(values[0])
        except (TypeError, ValueError):
            continue  # skip if conversion fails

        # Build a dictionary for one row
        rows.append({
            "period": period,
            "value": val,
            "unit": unit,
            "label": label
        })

    # --------------------------
    # 4. Create DataFrame
    # --------------------------
    df = pd.DataFrame(rows)

    # Drop duplicates (if SCB returns the same month twice)
    df = df.drop_duplicates(subset=["period"])

    # Sort by period (so months are in order)
    df = df.sort_values("period")

    return df






