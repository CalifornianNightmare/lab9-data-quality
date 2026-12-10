# Laboratory 9: Data Quality Framework

## Prerequisites
Run Laboratory 8 first. Copy its generated `employees.db` into this project
directory. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the framework and generate charts

```bash
python data_quality_framework.py
```

## Run the dashboard

```bash
python dashboard.py
```

Open http://127.0.0.1:5000.

API endpoints:
- `/api/metrics`
- `/api/alerts`

## Run console notifications

```bash
python notifications.py
```

## Run automated tests

```bash
pytest -v
```

## Run the combined monitoring system

```bash
python run_system.py
```

The dashboard runs on port 5000 and console monitoring repeats every 60 seconds.
Stop the process with Ctrl+C.

## Email notifications (optional)
Email notifications are disabled by default. To enable them, edit `config.json`,
set `email.enabled` to `true`, set the sender and recipient addresses, and
place the provider's app password in the environment variable named by
`sender_password_env` (default: `DQ_EMAIL_APP_PASSWORD`).

Do not commit passwords or app credentials to GitHub.

## Implemented checks
- Completeness: percentage of non-null values per column.
- Accuracy: employee age, positive salary, and allowed department values.
- Consistency: non-negative experience and salary category correctness.
- Drift: current age, salary, and department distribution compared with a
  reference dataset when configured.
- Reporting: overall score, passed/failed check counts, and alerts.
- Visualizations: completeness, age distribution, and average salary by
  department.

## Reference data
The laboratory handout uses the current dataset as its own reference when no
reference is supplied. That demonstration fallback reports zero drift. For
real comparison, place a baseline CSV at `data/reference_data.csv`. It should
contain at least `age`, `salary`, and `department` columns. The framework uses
that file when present.
