# ==========================
# main.py
# ==========================
# This is the "orchestrator" of the whole project.
#
# Tasks handled here:
#   1. Configure logging (so we can track what happens).
#   2. Build the SCB query (using scb_fetcher.py).
#   3. Fetch the raw KPI data from SCB.
#   4. Transform the raw JSON into a clean DataFrame (using transform.py).
#   5. Save (upsert) the DataFrame into the database (using db.py).
#
# In short: fetch → transform → save → log
#
# Run the whole pipeline with:
# python -m src.main
# ==========================

import logging
import sys
from logging.handlers import RotatingFileHandler

# Import settings
from .config import LOG_FILE, START_YEAR, START_MONTH

# Import helper functions from our modules
from .scb_fetcher import build_query, fetch_scb_json
from .transform import json_to_df
from .db import upsert_dataframe


# ------------------------------------------------
# Configure logging
# ------------------------------------------------
def setup_logging():
    """
    Configure logging so messages go both to console and to a log file.
    We use a rotating file handler to avoid infinite log growth.
    """
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Define log format: timestamp | level | module | message
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    # File handler (rotates after ~1 MB, keeps 3 backups)
    fh = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    # Console handler (prints to terminal)
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    logger.addHandler(ch)


# ------------------------------------------------
# The main pipeline
# ------------------------------------------------
def run_pipeline():
    """
    Run the full data pipeline:
      1. Build the query (with correct months).
      2. Fetch JSON from SCB.
      3. Transform JSON → DataFrame.
      4. Save DataFrame into database.
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        logger.info("=== KPI pipeline started ===")

        # Step 1: Build query (months from START_YEAR/START_MONTH to today)
        payload = build_query(START_YEAR, START_MONTH)

        # Step 2: Fetch raw JSON data from SCB
        scb_json = fetch_scb_json(payload)

        # Step 3: Transform raw JSON → clean DataFrame
        df = json_to_df(scb_json)

        if df.empty:
            logger.warning("No data returned from SCB. Nothing to save.")
            return

        # Step 4: Save (upsert) DataFrame into SQLite database
        upsert_dataframe(df)

        logger.info("=== KPI pipeline finished successfully ===")

    except Exception as e:
        # If something fails, log full traceback and stop
        logger.exception("Pipeline failed: %s", e)
        raise  # re-raise the error so scheduler (Task Scheduler) notices


# ------------------------------------------------
# Entry point
# ------------------------------------------------
if __name__ == "__main__":
    run_pipeline()
