# ==========================
# scb_fetcher.py
# ==========================
# Handles communication with the SCB API (Statistics Sweden).
#
# Tasks:
#   1. Fetch dataset metadata (GET).
#   2. Identify the time variable and allowed month values.
#   3. Build a valid query with selected months.
#   4. Send the query (POST) and return the raw JSON response.
# ==========================

import datetime as dt
import logging
from typing import List, Dict, Optional

import requests
from .config import SCB_ENDPOINT

logger = logging.getLogger(__name__)


# ---- 1) Metadata ------------------------------------------------------------
def fetch_metadata() -> Dict:
    """GET the dataset metadata (variable list, allowed values, etc.)."""
    r = requests.get(SCB_ENDPOINT, timeout=30, headers={"Accept": "application/json"})
    if not r.ok:
        logger.error("Metadata GET failed: %s", r.text)
        r.raise_for_status()
    return r.json()


def _find_time_var(meta: Dict) -> Dict:
    """
    Return the time variable entry from metadata, which has:
      - code (e.g. 'Tid')
      - values (e.g. ['1980M01', ...])
    """
    for var in meta.get("variables", []):
        if var.get("time") is True:
            return var
    # Fallback if 'time': True is missing: look for common names
    for var in meta.get("variables", []):
        if var["code"].lower() in ("tid", "time", "månad", "manad", "month"):
            return var
    raise ValueError("Could not find a time variable in metadata.")


def _find_contents_code(meta: Dict, wanted_text: str = "KPI, fastställda tal") -> str:
    """
    Return the correct 'content code' (e.g. '000004VU') for the KPI label we want.
    Many PxWeb/SCB datasets expose content codes via either:
      - a dedicated 'contents' / 'contentsCode' structure, or
      - a variable named 'ContentsCode'.
    We check both patterns.
    """
    # Pattern A: variable named 'ContentsCode'
    for var in meta.get("variables", []):
        if var["code"].lower() == "contentscode":
            values = var.get("values", [])
            texts = var.get("valueTexts", [])
            for code, txt in zip(values, texts):
                if txt.strip().lower() == wanted_text.lower():
                    return code
            if values:
                return values[0]

    # Pattern B: top-level 'contents' (common in newer PxWeb metadata)
    # Example shape: "contents": [{"code":"000004VU","text":"KPI, fastställda tal", ...}, ...]
    for c in meta.get("contents", []):
        txt = (c.get("text") or "").strip().lower()
        if txt == wanted_text.lower():
            return c.get("code")

    # Last resort: if there is exactly one content entry, use it
    contents = meta.get("contents", [])
    if len(contents) == 1 and contents[0].get("code"):
        return contents[0]["code"]

    raise ValueError("Could not determine the content code for 'KPI, fastställda tal'.")


# ---- 2) Month range (and clamping to allowed values) -----------------------
def _month_range(
    start_year: int, start_month: int,
    end_year: Optional[int] = None, end_month: Optional[int] = None
) -> List[str]:
    """Generate months as ['YYYYM01', ..., 'YYYYM12'] in SCB format."""
    if end_year is None or end_month is None:
        today = dt.date.today()
        end_year, end_month = today.year, today.month

    y, m = start_year, start_month
    out = []
    while (y < end_year) or (y == end_year and m <= end_month):
        out.append(f"{y}M{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def _intersect_with_allowed(requested: List[str], allowed: List[str]) -> List[str]:
    """Keep only those months that the dataset actually has."""
    allowed_set = set(allowed)
    filtered = [x for x in requested if x in allowed_set]
    if not filtered:
        raise ValueError("No requested months are available in this dataset.")
    return filtered


# ---- 3) Build query --------------------------------------------------------
def build_query(
    start_year: int, start_month: int,
    end_year: Optional[int] = None, end_month: Optional[int] = None
) -> Dict:
    """
    Build a valid PxWeb request payload.
    Key points:
      - Use 'contentCodes': ['<code>'] at top level (many SCB tables require this).
      - Use the discovered time variable code (e.g. 'Tid').
      - Only request months that exist in the dataset.
    """
    meta = fetch_metadata()

    # Find content code for "KPI, fastställda tal"
    contents_code = _find_contents_code(meta, "KPI, fastställda tal")

    # Find time variable and allowed month values from metadata
    time_var = _find_time_var(meta)
    time_code = time_var["code"]
    allowed_months = time_var.get("values", [])  # huge list like ['1980M01', ..., '2025M07']

    # Generate our desired range and clamp to allowed
    requested_months = _month_range(start_year, start_month, end_year, end_month)
    months = _intersect_with_allowed(requested_months, allowed_months)

    payload = {
        # PxWeb expects the time selection under "query"
        "query": [
            {
                "code": time_code,
                "selection": {"filter": "item", "values": months},
            }
        ],
        # PxWeb expects the content code(s) here (top level)
        "contentCodes": [contents_code],
        "response": {"format": "json"},
    }

    # Helpful for debugging
    logger.debug("Built payload: %s", payload)
    return payload


# ---- 4) POST the query -----------------------------------------------------
def fetch_scb_json(payload: Dict) -> Dict:
    """POST the request to SCB and return the JSON data (or raise for 4xx/5xx)."""
    logger.info("Requesting SCB data from %s", SCB_ENDPOINT)
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Accept": "application/json",
    }
    r = requests.post(SCB_ENDPOINT, json=payload, headers=headers, timeout=30)

    if not r.ok:
        # SCB sometimes returns just "Bad Request"; still log it so we see something.
        logger.error("SCB error body: %s", r.text)
        r.raise_for_status()

    return r.json()
