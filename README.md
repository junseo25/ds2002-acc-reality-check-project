# ACC Reality Check

We compare ACC men's basketball records with Torvik ratings, opponent strength, close-game results, efficiency, and player scoring. The notebook combines saved ESPN responses with dated Torvik snapshots, loads SQLite, answers six questions with SQL, and calls our results API.

## Team

| Member | Role listed in the notebook |
| --- | --- |
| Mark Chernov | Ratings CSV and name crosswalk |
| Jun Seo Lee | ESPN extraction and box scores |
| Michael Tague | SQLite schema and queries |
| Jun Seo Lee | API and PythonAnywhere |
| Michael Tague | Independent published API chart, assigned and awaiting completion |

## Start here

Use [Notebooks/final_notebook_with_questions_answered.ipynb](Notebooks/final_notebook_with_questions_answered.ipynb). It is the combined notebook with Q1 through Q6 and saved outputs. The older final_notebook.ipynb ends earlier and is retained as a record of the team's work. Files in Scratch are working copies.

The current analysis uses games from November 1 through December 14, 2026 and ratings through December 15. It contains 205 completed games and all 18 ACC teams, with 10 to 13 games per team. The six answers and the presentation numbers use these same cutoffs.

## Sources and pull dates

| Source | Address | Dates used |
| --- | --- | --- |
| Torvik team ratings | https://barttorvik.com/2027_team_results.csv | Genuine saved snapshots dated December 10 and December 15, 2026 |
| ESPN ACC scoreboard | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard | One date at a time from November 1 through December 14, with the latest refresh on December 15 |
| ESPN game summaries | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary | Saved summaries for completed games, with the latest refresh on December 15 |

The scoreboard uses groups=2, dates=YYYYMMDD, and limit=200. The summary uses event=GAME_ID. Raw responses and dated CSV files are in Notebooks/Scratch/raw. The original retrieval time of every historical cached JSON file was not recorded. December 15 is the refresh date for the current dataset, rather than a claim that every cached response was first downloaded that day.

## Run locally in VS Code

Open this repository as the VS Code project folder. Install Python 3.10 or later, select a notebook kernel, then install the notebook packages.

```powershell
python -m pip install -r requirements.txt
```

Restart the kernel and run every cell in the combined notebook. The setup finds the repository from the current folder or its parent. If needed, set ACC_PROJECT_DIR to your repository path before starting the kernel. submission_settings.json holds the analysis cutoffs and public links. The notebook stops if required source files are missing.

To run the API in a separate terminal, use the command below and keep that terminal open.

```powershell
python -m uvicorn main:app --app-dir api --host 127.0.0.1 --port 8000
```

The notebook calls the published API by default. For a local development run, set ACC_API_URL to http://127.0.0.1:8000 before starting its kernel. A local preview is reported separately in the submission self-check and does not establish that the published API works.

## Run in Google Colab

Open the combined notebook from GitHub in Colab. The default USE_GOOGLE_DRIVE setting is False, so the setup clones the current repository into the runtime only when its folder does not already exist. It keeps an existing checkout. Install the notebook requirements in a setup cell if your runtime is missing a package.

For persistent storage, copy the current repository into /content/drive/MyDrive/DS2002/Final Project, set USE_GOOGLE_DRIVE to True, approve the Drive mount, and run all cells. Change COLAB_PROJECT_DIR if your Drive folder is elsewhere. Save new snapshots and changed files to Drive before a runtime-only session ends.

Torvik can refuse Colab requests. Download a new CSV in your own browser and save it in the raw folder as torvik_YYYY-MM-DD.csv using the actual download date. Our notebook reads those saved files.

## Database

acc.db is the database used by the notebook and API. Each game has two team-game rows. Ratings include all 365 Division I teams in each snapshot.

| Table | One row per | Primary key | Current rows |
| --- | --- | --- | --- |
| teams | Team appearing in the games | espn_id | 167 |
| team_crosswalk | Source spelling | source and source_name | 333 |
| ratings | Team and snapshot date | snapshot_date and team | 730 |
| games | Completed game | game_id | 205 |
| team_games | Team and game | game_id and team_id | 410 |
| player_games | Player and game | game_id and player_id | 4463 |
| team_scoring | Source-backed scoring play without an athlete | game_id and play_id | 1 |

The notebook loads with INSERT OR REPLACE, runs the load twice, and checks that counts do not change. Player points plus unassigned team scoring must equal the official scores. [DECISION_LOG.csv](DECISION_LOG.csv) records the data decisions and affected counts. Section 14 shows the same log and the names before and after manual fixes.

## API

Deployment address https://junseo25.pythonanywhere.com

Interactive documentation https://junseo25.pythonanywhere.com/docs

| Route | Result |
| --- | --- |
| /teams | All 18 ACC teams with record, adjusted efficiency margin, opponent Barthag, coverage, and a descriptive label |
| /teams/{team} | One ACC team's summary and latest five games, or 404 for an unknown team |
| /games?date=YYYY-MM-DD | Games on the Eastern date, or 400 for an invalid date |
| /matchup?a=Virginia&b=Pittsburgh | Current ratings, Barthag favorite, and the signed efficiency-margin difference |
| /leaders?stat=points | ACC players ranked per appearance for points, rebounds, assists, steals, or blocks, or 400 for another value |

The API reads only acc.db. It makes no requests to ESPN or Torvik. The labels are project choices. A strong record means at least 75 percent wins. A strong record against weaker opponents also has average opponent Barthag below 0.5. A losing record is below 50 percent wins. These labels are not Torvik categories.

The leaders route counts appearances recorded in player_games and applies no minimum-games filter. It ranks the unrounded averages and rounds the displayed value to two decimal places. /matchup is a comparison of current ratings, with no home-court adjustment. It is separate from Q6, which uses ratings dated before each game.

Run the published route checks with the command below.

```powershell
python api/check_routes.py
```

The 69 local TestClient checks can be rerun with python api/check_local.py after installing the root requirements.

See [api/DEPLOYMENT.md](api/DEPLOYMENT.md) for the class PythonAnywhere deployment steps.

## Charts and presentation

Charts 1 through 3 come from the Q1, Q2, and Q3 SQL results. Chart 4 calls /teams with requests and charts the returned efficiency margins. The API response and retrieval provenance are saved alongside its image in presentation_assets. The Q5 leading-scorer chart is an additional chart.

[Presentation slides](https://docs.google.com/presentation/d/1Ga4czd_tMq_k9Utqxk5HVh6vjwF99_xNVPlCoLT9D2w/edit)

[Recording outline and speaker draft](presentation/PRESENTATION_SCRIPT.md)

Presentation video is still to be recorded. Add its shared link to video_url in submission_settings.json and here before submission. The recording must run eight minutes or less, include every member speaking, and show a live API call.

Jun Seo owns the API, and Michael is assigned to make and verify Chart 4 from the published API. Michael's independent chart run, review of all five reflection paragraphs, and a fresh Colab run by another teammate still need confirmation. All 64 code cells have passed our compatibility check in a fresh Colab runtime without mounting Drive. This check does not replace the independent teammate run. Fill in the real names and confirmations in submission_settings.json after those actions happen. The notebook reports these items as pending until then.

## Reflection and class sources

The five reflection answers are in [REFLECTIONS.md](REFLECTIONS.md) and displayed in Section 16 of the notebook. They are drafted from the documented pipeline and need each member's contribution before submission.

[CLASS_ALIGNMENT.md](CLASS_ALIGNMENT.md) links each major addition to the professor's November 30 SQL clinic, December 2 API studio, starter template, or PythonAnywhere example.

## Final refresh and submission

Save a genuine Torvik snapshot each remaining day through December 18. Missing historical snapshots cannot be created retrospectively. Update the games_through and ratings_through settings when choosing the final cutoff, rerun the notebook, revise the written findings and slides from those results, upload the same database to PythonAnywhere, and reload the site. Confirm that Chart 4's API checks agree with Q1.

Have a teammate restart and run the final notebook in Colab, verify the independent API chart, review the reflection, and test the video link in a private browser window. Push the final saved notebook, database, API code, documentation, and presentation assets.

One member submits the repository URL, API URL, and video link in Canvas by December 18, 2026 at 11.59 pm Eastern. The complete requirements are in the [capstone brief](https://github.com/jasontpv/DS2002FA26/blob/main/notebooks/08-capstone-acc/DS2002%20Capstone%20%E2%80%94%20ACC%20Reality%20Check.pdf).
