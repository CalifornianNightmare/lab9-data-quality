# Laboratory 9: Data Quality Framework

The project source code is in [lab9_data_quality/](./lab9_data_quality/).

## Contents
- Data quality checks and report generation
- Flask dashboard and API endpoints
- Console and optional email notifications
- Employee and reference CSV data
- Automated tests and setup instructions

## Run
Complete Laboratory 8 first. Copy its generated `employees.db` into
`lab9_data_quality/`. Then:

```bash
cd lab9_data_quality
python -m pip install -r requirements.txt
python data_quality_framework.py
python dashboard.py
```

Open http://127.0.0.1:5000 for the dashboard. For automated tests, run
`pytest -v`. The combined dashboard and notification process starts with
`python run_system.py`.

## Test evidence and limitations
The recorded framework run reported 100.0% quality, 16/16 checks passed, and
zero alerts. Automated tests reported 8 passed. Console notification output
was verified.

The Flask dashboard could not be started in the test environment because Flask
was not installed and package installation was blocked by network resolution.
The HTML preview was prepared separately. SMTP email is optional and was not
sent. See `evidence/` for logs.
