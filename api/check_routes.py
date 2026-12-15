"""Run the class requests checks against the team's published API."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = os.environ.get("ACC_API_URL", "https://junseo25.pythonanywhere.com").rstrip("/")
calls = [
    ("/teams", {}, 200),
    ("/teams/Virginia", {}, 200),
    ("/games", {"date": "2026-12-14"}, 200),
    ("/matchup", {"a": "Virginia", "b": "Pittsburgh"}, 200),
    ("/leaders", {"stat": "points"}, 200),
    ("/leaders", {"stat": "rebounds"}, 200),
    ("/leaders", {"stat": "assists"}, 200),
    ("/leaders", {"stat": "steals"}, 200),
    ("/leaders", {"stat": "blocks"}, 200),
    ("/teams/UnknownTeam", {}, 404),
    ("/leaders", {"stat": "wins"}, 400),
    ("/games", {"date": "2026-02-30"}, 400),
    ("/docs", {}, 200),
]
results = []
for path, params, expected in calls:
    response = requests.get(API_URL + path, params=params, timeout=30)
    print(path, response.status_code)
    assert response.status_code == expected, (path, response.status_code, response.text[:200])
    if path == "/leaders" and expected == 200:
        players = response.json()["players"]
        averages = [row["total"] / row["games_played"] for row in players]
        assert averages == sorted(averages, reverse=True)
    results.append({"path": path, "params": params, "status": response.status_code})

teams = requests.get(API_URL + "/teams", timeout=30)
teams.raise_for_status()
assert len(teams.json()) == 18

report = {
    "api_url": API_URL,
    "checked_at_utc": datetime.now(timezone.utc).isoformat(),
    "checks": results,
    "acc_teams": len(teams.json()),
}
output = Path(__file__).resolve().parent.parent / "submission_checks"
output.mkdir(exist_ok=True)
(output / "live_api_checks.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("All published route checks passed")
