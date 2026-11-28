import requests

URL = "https://api.github.com/repos/streamlit/streamlit/actions/runs"

response = requests.get(URL, params={"per_page": 5}, timeout=30)
print("Status code:", response.status_code)

data = response.json()
print("Total runs:", data["total_count"])

for run in data["workflow_runs"]:
    print(run["id"], run["name"], run["status"], run["conclusion"], run["run_started_at"])