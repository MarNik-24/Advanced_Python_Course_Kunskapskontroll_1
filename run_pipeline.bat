@echo off
REM Hide command output for cleaner log window

CALL C:\Users\marya\anaconda3\Scripts\activate.bat
REM Load Anaconda into this shell

CALL conda activate kk1
REM Activate your project environment (kk1)

cd /d C:\Git\Advanced_Python_Course\Kunskapskontroll_1
REM Change to the project folder (so relative paths work)

python -m src.main
REM Run the pipeline (fetch, transform, save to DB)

python export_csv.py
REM Export results from database into CSV

