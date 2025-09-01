
# Kunskapskontroll 1 – Advanced Python Programming

This project demonstrates how to build a small data pipeline in Python.
The pipeline fetches official KPI data (Consumer Price Index) from **Statistiska centralbyrån (SCB)** using their public API, transforms it into a clean format, and stores the results in a SQLite database.

## Project structure

```
Kunskapskontroll_1/
├── src/                # Python source code
│   ├── config.py       # Configuration (API endpoint, logging, etc.)
│   ├── scb_fetcher.py  # Fetch data from SCB API
│   ├── transform.py    # Transform raw JSON → DataFrame
│   ├── db.py           # Save data into SQLite
│   └── main.py         # Pipeline entry point
├── tests/              # Pytest unit tests
├── data/               # Database (created after first run)
├── logs/               # Log files
├── export_csv.py       # Helper script to export DB → CSV
├── run_pipeline.bat    # Windows batch file for Task Scheduler automation
├── requirements.txt    # Python dependencies
└── .gitignore
```

## How to run

1. Create and activate the conda environment:

   ```bash
   conda create -n kk1 python=3.12 numpy<2 pandas requests sqlalchemy python-dotenv pytest -y
   conda activate kk1
   ```

2. Install extra packages if needed:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the pipeline:

   ```bash
   python -m src.main
   ```

   This fetches data from SCB and saves it into `data/kpi.sqlite`.

4. Export results to CSV:

   ```bash
   python export_csv.py
   ```

   This generates `data/kpi_monthly.csv`.

## Results

* The pipeline fetches monthly KPI (Consumer Price Index) data from SCB.
* Data is stored in `data/kpi.sqlite` (SQLite database).
* For easier sharing, you can export the data to `data/kpi_monthly.csv` using:

  ```bash
  python export_csv.py
  ```

### Example output (first rows of the CSV):

| period  | value  | unit  | label                | updated\_at          |
| ------- | ------ | ----- | -------------------- | -------------------- |
| 2023M07 | 405.67 | Index | KPI, fastställda tal | 2025-09-01T08:03:03Z |
| 2023M08 | 405.97 | Index | KPI, fastställda tal | 2025-09-01T08:03:03Z |
| 2023M09 | 408.05 | Index | KPI, fastställda tal | 2025-09-01T08:03:03Z |

## Automation

To keep the database updated automatically each month,
use `run_pipeline.bat` with Windows Task Scheduler.

This batch file:

1. Activates the conda environment (`kk1`).
2. Runs the pipeline (`python -m src.main`).
3. Exports results to CSV (`python export_csv.py`).

When scheduled (e.g. monthly on the 15th), the pipeline runs without manual intervention.

## Logging
All pipeline runs are logged to `logs/app.log`.

Each run records start, success, and error messages.  
This makes it easy to verify that the automation is working and to debug if something fails.

## Testing
Run all tests with:
```bash
pytest -v


