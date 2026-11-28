# CI health monitor (Python, SQLite, Grafana)

A small live monitoring project. A Python job pulls GitHub Actions workflow runs
for the open-source repository streamlit/streamlit from the public GitHub REST API
every 15 minutes, upserts them into SQLite, and a Grafana dashboard shows CI health,
with an alert on the failure rate.

> Public data only. Not affiliated with Volvo.

![CI monitoring dashboard](grafana/dashboard.png)

## How it works

GitHub REST API -> ingest.py (requests, pandas) -> ci.db (SQLite, one row per run,
upsert on run_id) -> Grafana (SQLite data source) -> dashboard and alert

## What the dashboard shows

- Total runs, failure rate, failed runs and average duration for the selected time range
- Runs per hour, stacked by result
- Share of results: success, failure, cancelled, skipped, in progress
- Latest runs table and average duration by workflow
- A workflow filter for all panels
- An alert when the failure rate over the last 6 hours stays above 10% for 15 minutes

Failure rate = failed / (success + failed). Skipped and cancelled runs are excluded,
because they would dilute the rate.

## Run it locally (Windows)

1. Create and activate a virtual environment, then `pip install -r requirements.txt`
2. `python ingest.py` creates `ci.db`. Running it again adds new runs and updates
   changed ones, without duplicates.
3. Optional: schedule `run_ingest.bat` every 15 minutes with Windows Task Scheduler
   (edit the virtual environment folder name in the file to match yours).
4. Install Grafana OSS and the `frser-sqlite-datasource` plugin, then add a SQLite
   data source that points to your `ci.db`.
5. Import `grafana/ci_monitoring_dashboard.json` and choose that data source.

## Notes and limitations

- Duration is `updated_at - run_started_at`, an approximation of the run time.
- Without a token the GitHub API allows about 60 requests per hour; each load uses 2.