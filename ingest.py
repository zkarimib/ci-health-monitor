import sqlite3                                  
from datetime import datetime, timezone          
from pathlib import Path                         

import pandas as pd
import requests

REPO = "streamlit/streamlit"
URL = f"https://api.github.com/repos/{REPO}/actions/runs"
DB_PATH = Path(__file__).parent / "ci.db"        

COLUMNS = [                                      
    "run_id", "workflow", "event", "branch", "status", "conclusion",
    "started_at", "updated_at", "duration_min", "loaded_at",
]


# ---------- 1. get the data from the API ----------
def fetch_runs(pages=2):
    runs = []
    for page in range(1, pages + 1):
        response = requests.get(
            URL, params={"per_page": 100, "page": page}, timeout=30
        )
        response.raise_for_status()
        runs.extend(response.json()["workflow_runs"])
    return runs


# ---------- 2. turn the JSON into a table ----------
def to_table(runs):
    rows = []
    for run in runs:
        rows.append({
            "run_id": run["id"],
            "workflow": run["name"],
            "event": run["event"],
            "branch": run["head_branch"],
            "status": run["status"],
            "conclusion": run["conclusion"],
            "started_at": run["run_started_at"],
            "updated_at": run["updated_at"],
        })
    df = pd.DataFrame(rows)

    start = pd.to_datetime(df["started_at"])
    end = pd.to_datetime(df["updated_at"])
    df["duration_min"] = ((end - start).dt.total_seconds() / 60).round(1)
    df.loc[df["status"] != "completed", "duration_min"] = None
    return df


# ---------- 3. save into SQLite (upsert) ----------    
def save(df):
    df = df.copy()
    df["loaded_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    df = df.astype(object).where(df.notna(), None)

    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id       INTEGER PRIMARY KEY,
            workflow     TEXT,
            event        TEXT,
            branch       TEXT,
            status       TEXT,
            conclusion   TEXT,
            started_at   TEXT,
            updated_at   TEXT,
            duration_min REAL,
            loaded_at    TEXT
        )
    """)
    con.executemany(
        "INSERT OR REPLACE INTO runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        df[COLUMNS].itertuples(index=False, name=None),
    )
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
    con.close()
    return total


# ---------- run ----------
runs = fetch_runs()
df = to_table(runs)
total = save(df)                                 
print(f"Fetched {len(df)} runs. Rows in database: {total}")