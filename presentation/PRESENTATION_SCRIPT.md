# Recording outline

This is a draft for a recording of about seven minutes, leaving time for slide changes and a live request. Confirm the speaking assignments with the team and rehearse with a timer. Keep the final recording under eight minutes.

| Part | Suggested speaker | Target time |
| --- | --- | --- |
| Question, sources and crosswalk | Mark Chernov | 55 seconds |
| ESPN extraction and one failure | Jun Seo Lee | 65 seconds |
| SQLite and Q1 | Michael Tague | 65 seconds |
| Q2 and Q3 | Mark Chernov | 70 seconds |
| Q4 and Q5 | Michael Tague | 65 seconds |
| Q6 and live API | Jun Seo Lee | 75 seconds |
| Limitation and closing | All members, one short point each | 25 seconds |

## Mark opens with the question and sources

We asked whether ACC teams are as strong as their records suggest, or whether their results look different after accounting for their opponents. We combined ESPN's completed games and box scores with dated Torvik ratings. The current database covers November 1 through December 14 and contains 205 games involving all 18 ACC schools. Each ACC team has played between ten and thirteen games.

The schools do not always have the same names in the two sources. Miami becomes Miami FL in Torvik, and SE Louisiana becomes Southeastern Louisiana. We used automatic cleaning with an explicit dictionary of fixes. All eighteen ACC schools match. Adams State remains unrated, and we report that missing rating instead of treating it as zero.

## Jun explains extraction and the scoring failure

We request one scoreboard date at a time and save both the scoreboard and each completed game's summary. Reruns read the saved files, except when a cached scoreboard still contains unfinished games. Temporary request failures are retried, while missing required statistics stop the pipeline.

We converted UTC start times to America/New_York before assigning dates. That changed the calendar date for 130 of our 205 games. Keeping both timestamps helps us check the conversion.

One scoring assertion failed because the player totals were two points below a team's official score. The play-by-play explicitly recorded a team scoring play without an athlete. We kept that one play in a separate team_scoring table. We could then reconcile the score without assigning points to an invented player.

## Michael explains SQLite and Question 1

Our seven SQLite tables keep teams, source names, dated ratings, games, team-game rows, player-game rows, and unassigned scoring. Primary keys and INSERT OR REPLACE make the load repeatable. Loading twice leaves the counts unchanged, and the scoring checks pass.

For Question 1, all eighteen records calculated from our games match the December 15 Torvik file. Virginia went eleven and one with an adjusted efficiency margin of plus 27.28. Pittsburgh went ten and one with plus 13.86. Louisville went seven and four but had a margin of plus 23.46. Louisville therefore looks stronger by adjusted efficiency than its record alone suggests. These are different views of the results, and the comparison by itself does not establish why the gaps exist.

## Mark presents Questions 2 and 3

Louisville had the highest average opponent Barthag at 0.7249 across eleven rated opponents. It ranked first in our measure and Torvik's strength of schedule. North Carolina was second in our calculation and fourth in Torvik's. Our measure is a simple opponent average, so the two rankings need not agree. California had one unrated opponent among twelve games, which we excluded from its average and counted separately.

For close games, Notre Dame and SMU each had three close wins out of ten wins, so thirty percent of their wins were decided by five points or fewer. They played thirteen and twelve games respectively. Comparing the first and latest complete five-game windows, Syracuse's average margin increased by 6.8 points across its ten games. Clemson's decreased by 17.2 across eleven games. Those margins are unadjusted, so a change in opponents could contribute to the trend.

## Michael presents Questions 4 and 5

Georgia Tech had the fastest raw pace at 74.71 estimated possessions per game across twelve games. NC State led raw offense at 125.30 points per one hundred possessions over eleven games. Miami had the lowest raw defensive value at 88.89 across twelve games. In the adjusted ratings, NC State led offense at 123.48 and Duke had the lowest defense at 90.43. Lower defensive efficiency is better.

Question 5 uses each leading scorer's total points divided by the team's official total. Florida State's Sebastian Rancik scored 234 of 982 team points across eleven games. His 23.83 percent share was the largest. Syracuse had the smallest leading-scorer share at 14.04 percent. These are shares of total scoring, rather than an average of game-by-game percentages.

## Jun presents Question 6 and demonstrates the API

For Question 6, the latest saved rating must be dated before the game. Our first snapshot is December 10, so the current test includes fifteen games from December 11 through December 14. The favorite won eleven, giving 73.33 percent accuracy. Every prediction uses December 10. December 15 cannot be used to predict these games because its ratings already reflect their outcomes.

Open the live /docs page and call /teams/Virginia. Show its record and five latest games. Then show /leaders with points and an invalid stat value to demonstrate the error response. Keep this demonstration to about thirty seconds.

Our API reads the same acc.db and makes no outside source requests. Chart 4 calls /teams with requests and charts the returned adjusted margins. Before recording, the teammate who made the independent chart run should explain that call and confirm their role in submission_settings.json.

## Close with one limitation each

Mark can note that an unmatched school would affect the ratings joins, which is why all eighteen ACC matches are asserted.

Michael can note that raw game margins and current ratings answer different questions and should be interpreted with their game counts.

Jun can note that the two snapshots cover only a short prediction test. A longer evaluation needs genuine snapshots saved earlier in the season.

## Before uploading the recording

- Confirm every member speaks and contributed to the reflections.
- Confirm the independent API chart run and a fresh Colab run.
- Rehearse with a timer and keep the recording under eight minutes.
- Open the uploaded video from a private browser window.
- Put the real shared video link in the README and submission_settings.json.
- Submit the repository URL, live API URL, and video URL in Canvas.
