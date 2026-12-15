# How the project uses class material

The API and notebook additions follow the professor's examples. The original team extraction, schema, and six SQL analyses remain the basis of the project.

| Project work | Class source | Pattern used |
| --- | --- | --- |
| SQLite summaries and joins | [November 30 SQL clinic](https://github.com/jasontpv/DS2002FA26/blob/main/notebooks/08-capstone-acc/2026-11-30%20%E2%80%94%20Analysis%20Clinic%20with%20SQL%20in%20SQLite%20%E2%80%94%20Lecture.ipynb) | WITH, GROUP BY, AVG, SUM, CASE, joins and window functions |
| Q6 snapshot rule | November 30 SQL clinic, Pattern 2 | A correlated MAX subquery selects the latest snapshot strictly before the game date |
| Repeatable loads | November 30 SQL clinic, Pattern 4 | Primary keys and INSERT OR REPLACE, followed by a second load and count checks |
| API database access | [December 2 API studio](https://github.com/jasontpv/DS2002FA26/blob/main/notebooks/08-capstone-acc/2026-12-02%20%E2%80%94%20Building%20and%20Publishing%20Your%20API%20%E2%80%94%20Studio.ipynb), Part 1 | FastAPI route decorators, HTTPException, sqlite3.Row and a query helper |
| Safe request inputs | December 2 API studio, Part 1 | Question-mark placeholders for values and a fixed list of valid leader statistics |
| Route checks | December 2 API studio, Part 1 | TestClient with ordinary assert checks, including invalid inputs |
| API chart | December 2 API studio, Part 3 | requests.get, timeout, response checks, JSON, a DataFrame and Matplotlib |
| Deployment | [Class PythonAnywhere demo](https://github.com/jasontpv/DS2002FA26/tree/main/notebooks/08-capstone-acc/pythonanywhere-demo) | A database path based on main.py, FastAPI, Uvicorn and the pa website command |
| Decision log and reflection | [Starter template](https://github.com/jasontpv/DS2002FA26/blob/main/notebooks/08-capstone-acc/2026-11-18%20%E2%80%94%20ACC%20Reality%20Check%20Starter%20%E2%80%94%20Template.ipynb), Sections 5 to 8 | Counts for data decisions, API evidence, five reflection answers and the video link |

## Small setup additions

submission_settings.json holds dates, public links, and completion details in one place. It uses the JSON reading already used for cached API responses. The Colab setup uses os paths, a Boolean choice between Drive and the runtime disk, and git clone only when a checkout does not already exist. It never deletes an existing checkout.

The API opens one SQLite connection for a request and closes it afterward. It checks the database file first so a missing upload cannot silently create an empty acc.db. No API route contacts ESPN or Torvik. The leader route chooses a SQL column only from five hard-coded names, following the studio's allowlist example.

The labels returned by /teams are simple descriptions. A strong record means a winning percentage of at least 75 percent. If that record also has average opponent Barthag below 0.5, its label says strong record against weaker opponents. A record below 50 percent is labeled losing record. These thresholds are choices for this project and are not Torvik categories or a predictive model.
