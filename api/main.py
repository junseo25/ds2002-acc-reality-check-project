"""ACC results API using the December 2 FastAPI and SQLite class pattern."""

import os
import sqlite3
from datetime import date as calendar_date

from fastapi import FastAPI, HTTPException


# In the repository the database is one folder above this file.
# The deployment package puts main.py and acc.db together.
API_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("ACC_DB_PATH", os.path.join(API_DIR, "acc.db"))
if not os.path.isfile(DB_PATH) and "ACC_DB_PATH" not in os.environ:
    DB_PATH = os.path.abspath(os.path.join(API_DIR, "..", "acc.db"))

app = FastAPI(
    title="ACC Reality Check",
    description="Completed ACC games and saved Torvik ratings from acc.db.",
    version="1.0.0",
)


def query(sql, params=()):
    """Use one connection per request and bind request values with placeholders."""
    if not os.path.isfile(DB_PATH) or os.path.getsize(DB_PATH) == 0:
        raise HTTPException(status_code=503, detail="The database is unavailable")
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]
    except sqlite3.DatabaseError:
        raise HTTPException(status_code=503, detail="The database could not be read")
    finally:
        conn.close()


def coverage():
    return query("""
        SELECT (SELECT MAX(snapshot_date) FROM ratings) AS ratings_date,
               MIN(game_date) AS first_game_date,
               MAX(game_date) AS last_game_date,
               COUNT(*) AS completed_games
        FROM games
    """)[0]


TEAM_SUMMARY_SQL = """
WITH latest_ratings AS (
    SELECT * FROM ratings
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM ratings)
), records AS (
    SELECT team_id, COUNT(*) AS games_played,
           SUM(margin > 0) AS wins, SUM(margin < 0) AS losses,
           MIN(game_date) AS first_game_date,
           MAX(game_date) AS last_game_date
    FROM team_games
    GROUP BY team_id
), opponents AS (
    SELECT tg.team_id, COUNT(r.barthag) AS rated_opponents,
           COUNT(*) - COUNT(r.barthag) AS unrated_opponents,
           AVG(r.barthag) AS avg_opponent_barthag
    FROM team_games tg
    JOIN teams other ON other.espn_id = tg.opponent_id
    LEFT JOIN latest_ratings r ON r.team = other.torvik_name
    GROUP BY tg.team_id
)
SELECT t.espn_id AS team_id, t.espn_name AS team,
       s.games_played, s.wins, s.losses,
       ROUND(100.0 * s.wins / NULLIF(s.games_played, 0), 1) AS win_pct,
       ROUND(r.adjoe - r.adjde, 2) AS efficiency_margin,
       r.barthag, r.adjoe, r.adjde, r.snapshot_date AS ratings_date,
       ROUND(o.avg_opponent_barthag, 4) AS avg_opponent_barthag,
       o.rated_opponents, o.unrated_opponents,
       s.first_game_date, s.last_game_date,
       CASE
         WHEN s.games_played IS NULL THEN 'No completed games'
         WHEN 1.0 * s.wins / s.games_played >= 0.75
              AND o.avg_opponent_barthag < 0.5
           THEN 'Strong record against weaker opponents'
         WHEN 1.0 * s.wins / s.games_played >= 0.75
           THEN 'Strong record'
         WHEN 1.0 * s.wins / s.games_played < 0.5
           THEN 'Losing record'
         ELSE 'Mixed record'
       END AS label
FROM teams t
LEFT JOIN records s ON s.team_id = t.espn_id
LEFT JOIN opponents o ON o.team_id = t.espn_id
LEFT JOIN latest_ratings r ON r.team = t.torvik_name
WHERE t.is_acc = 1
"""


def find_team(name):
    rows = query("""
        SELECT t.* FROM teams t
        WHERE lower(t.espn_name) = lower(?)
           OR lower(t.torvik_name) = lower(?)
           OR t.espn_id = ?
           OR t.espn_id IN (
               SELECT espn_id FROM team_crosswalk
               WHERE lower(source_name) = lower(?)
           )
    """, (name, name, name, name))
    if not rows:
        raise HTTPException(status_code=404, detail="Team not found")
    return rows[0]


@app.get("/")
def root():
    return {
        "project": "ACC Reality Check",
        "coverage": coverage(),
        "docs": "/docs",
        "routes": ["/teams", "/teams/{team}", "/games", "/matchup", "/leaders"],
    }


@app.get("/teams")
def list_teams():
    """Return all 18 ACC teams using the newest saved ratings."""
    return query(TEAM_SUMMARY_SQL + " ORDER BY efficiency_margin DESC, team")


@app.get("/teams/{team}")
def one_team(team: str):
    matched = find_team(team)
    if not matched["is_acc"]:
        raise HTTPException(status_code=404, detail="ACC team not found")
    summary = query(
        TEAM_SUMMARY_SQL + " AND t.espn_id = ?", (matched["espn_id"],)
    )[0]
    summary["last_five_games"] = query("""
        SELECT tg.game_id, tg.game_date, other.espn_name AS opponent,
               tg.site, tg.points_for, tg.points_against, tg.margin
        FROM team_games tg
        JOIN teams other ON other.espn_id = tg.opponent_id
        JOIN games g ON g.game_id = tg.game_id
        WHERE tg.team_id = ?
        ORDER BY g.start_time_utc DESC, tg.game_id DESC
        LIMIT 5
    """, (matched["espn_id"],))
    return summary


@app.get("/games")
def games_on_date(date: str):
    try:
        parsed = calendar_date.fromisoformat(date)
        if parsed.isoformat() != date:
            raise ValueError
    except ValueError:
        raise HTTPException(status_code=400, detail="Use a date written as YYYY-MM-DD")
    return query("""
        SELECT g.game_id, g.game_date, g.start_time_utc,
               h.espn_name AS home_team, a.espn_name AS away_team,
               g.home_score, g.away_score, g.neutral_site
        FROM games g
        JOIN teams h ON h.espn_id = g.home_team_id
        JOIN teams a ON a.espn_id = g.away_team_id
        WHERE g.game_date = ?
        ORDER BY g.start_time_utc, g.game_id
    """, (date,))


@app.get("/matchup")
def matchup(a: str, b: str):
    first = find_team(a)
    second = find_team(b)
    if first["espn_id"] == second["espn_id"]:
        raise HTTPException(status_code=400, detail="Choose two different teams")
    snapshot = coverage()["ratings_date"]
    teams = []
    for team in [first, second]:
        ratings = query("""
            SELECT snapshot_date, adjoe, adjde, barthag,
                   ROUND(adjoe - adjde, 2) AS efficiency_margin
            FROM ratings WHERE team = ? AND snapshot_date = ?
        """, (team["torvik_name"], snapshot))
        if not ratings:
            raise HTTPException(status_code=404, detail="A team has no rating in the newest snapshot")
        teams.append({"team": team["espn_name"], **ratings[0]})
    favorite = None
    if teams[0]["barthag"] > teams[1]["barthag"]:
        favorite = teams[0]["team"]
    elif teams[1]["barthag"] > teams[0]["barthag"]:
        favorite = teams[1]["team"]
    return {
        "ratings_date": snapshot,
        "team_a": teams[0],
        "team_b": teams[1],
        "favorite": favorite,
        "efficiency_margin_gap_a_minus_b": round(
            teams[0]["efficiency_margin"] - teams[1]["efficiency_margin"], 2
        ),
        "note": "Current descriptive comparison using Barthag without a location adjustment",
    }


# A fixed dictionary chooses the SQL column. Request values never become SQL text.
LEADER_QUERIES = {}
for stat in ["points", "rebounds", "assists", "steals", "blocks"]:
    LEADER_QUERIES[stat] = """
        SELECT pg.player_id, MAX(pg.player_name) AS player,
               t.espn_name AS team, COUNT(*) AS games_played,
               MIN(pg.game_date) AS first_game_date,
               MAX(pg.game_date) AS last_game_date,
               SUM(pg.""" + stat + """) AS total,
               ROUND(AVG(pg.""" + stat + """), 2) AS per_game
        FROM player_games pg
        JOIN teams t ON t.espn_id = pg.team_id
        WHERE t.is_acc = 1
        GROUP BY pg.team_id, pg.player_id, t.espn_name
        ORDER BY AVG(pg.""" + stat + """) DESC, total DESC, player, pg.player_id
    """


@app.get("/leaders")
def leaders(stat: str = "points"):
    if stat not in LEADER_QUERIES:
        raise HTTPException(
            status_code=400,
            detail="Choose points, rebounds, assists, steals, or blocks",
        )
    return {"stat": stat, "coverage": coverage(), "players": query(LEADER_QUERIES[stat])}
