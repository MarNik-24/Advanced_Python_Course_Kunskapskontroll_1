# ==========================
# tests/test_fetcher.py
# ==========================
# Unit tests for src/scb_fetcher.py
# - Verify month range helper
# - Verify request payload shape for PxWeb/SCB
# ==========================

from src.scb_fetcher import build_query, _month_range


def test_month_range_starts_correctly():
    """The first month should match the given start (and sequence should be correct)."""
    months = _month_range(2023, 7, 2023, 9)
    assert months == ["2023M07", "2023M08", "2023M09"]


def test_build_query_shape_and_codes():
    """
    Payload should follow PxWeb shape:
      - top-level 'contentCodes' (list with 1 code)
      - 'query' contains exactly one item: the time variable (e.g. 'Tid')
      - 'response' has format 'json'
    """
    q = build_query(2023, 7, 2023, 9)

    # Top-level keys
    assert "query" in q
    assert "response" in q
    assert "contentCodes" in q

    # contentCodes: non-empty list with string code
    assert isinstance(q["contentCodes"], list)
    assert len(q["contentCodes"]) == 1
    assert isinstance(q["contentCodes"][0], str)

    # query: exactly one dimension = time var with a non-empty values list
    assert isinstance(q["query"], list)
    assert len(q["query"]) == 1
    time_dim = q["query"][0]
    assert "code" in time_dim and "selection" in time_dim
    assert "values" in time_dim["selection"]
    assert isinstance(time_dim["selection"]["values"], list)
    assert len(time_dim["selection"]["values"]) >= 1

    # response format
    assert q["response"].get("format") == "json"
