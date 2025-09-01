# ==========================
# config.py
# ==========================
# This module defines the configuration (settings) for the project.
# Instead of hardcoding file paths, API links, or database details in
# every script, we put them here. Other modules just import what they need.
#
# Goal: centralize all "settings" so the program is easier to maintain
# and update in the future.
# ==========================

from pathlib import Path   # Used to handle file and folder paths
import os                  # Used to read environment variables
from dotenv import load_dotenv  # Used to load settings from a .env file if we want

# Load .env if present
load_dotenv()

# --------------------------
# Project paths
# --------------------------
# Find the project root folder (one level up from this file: "src/") 
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Define where we keep data (e.g., the SQLite database)
DATA_DIR = PROJECT_ROOT / "data"

# Define where logs will be written
LOG_DIR = PROJECT_ROOT / "logs"

# Make sure these folders exist (so the program does not crash if they are missing)
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------
# Database settings
# --------------------------
# By default, saves our SQLite database in data/kpi.sqlite.
# If DB_PATH is set in .env, we use that instead
DB_PATH = os.getenv("DB_PATH", str(DATA_DIR / "kpi.sqlite"))

# SQLAlchemy database URL for connecting to SQLite
DB_URL = f"sqlite:///{DB_PATH}"

# Name of the SQLite table we write to
TABLE_NAME = "kpi_monthly"
# --------------------------
# Logging settings
# --------------------------
# Path to the log file. Logs will be written here by main.py
LOG_FILE = LOG_DIR / "app.log"

# --------------------------
# SCB API settings
# --------------------------
# Endpoint (URL) to fetch KPI data from SCB
SCB_ENDPOINT = "https://api.scb.se/OV0104/v1/doris/sv/ssd/START/PR/PR0101/PR0101A/KPItotM"

# "ContentsCode" that identifies which KPI data we want (KPI, fastställda tal)
CONTENTS_CODE = "000004VU"

# Start point for fetching data
# The pipeline will fetch all months starting from this year/month until "now"
START_YEAR = 2023
START_MONTH = 7
