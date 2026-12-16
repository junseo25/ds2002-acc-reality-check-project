# Reflection

These paragraphs are a draft for review by Mark Chernov, Michael Tague, and Jun Seo Lee. Each member still needs to contribute their own edits before the team marks the reflection complete in submission_settings.json.

## The crosswalk

The sources did not always use the same school names. ESPN uses Miami, NC State, and Florida State, while Torvik uses Miami FL, N.C. State, and Florida St. Other fixes included UConn to Connecticut, Ole Miss to Mississippi, and SE Louisiana to Southeastern Louisiana. We kept a manual mapping alongside the automatic name cleaning so that these choices were visible. The finished crosswalk matched all 18 ACC teams and left Adams State unmatched because it has no Division I Torvik rating. An unmatched ACC school could disappear from a ratings join or leave its efficiency margin missing. Our assertions check that every ACC team matches and that two ESPN teams do not share one Torvik row.

## A pipeline decision

We converted start times from UTC to America/New_York before assigning a game date. That changed the calendar date for 130 of the 205 completed games in our current database. Using the UTC date would have placed many evening games on the following day. That would change which games a date route returns and could change which snapshot Question 6 considers eligible. We also kept the UTC start time, which lets us check the conversion and order games within a date. America/New_York handles the daylight saving change during the season. Using a fixed five-hour offset would not handle both parts of the season correctly.

## Trust

The most immediate risks in a daily run are a missing ratings snapshot and an ESPN response whose fields or game status have changed. A saved scoreboard can also become stale if we downloaded it before a game finished. Our extractor checks whether cached events are unfinished and requests those scoreboards again. It validates the events list, retries temporary request failures, and stops when required shooting statistics or scoring totals do not agree. A missing snapshot produces an error instead of an empty ratings table. Before publishing a new database, we would inspect the latest game date, snapshot date, unmatched names, and table counts, then run the scoring and repeated-load checks. Those checks would help us find a failed update before the API serves misleading results.

## Our numbers and Torvik's

Louisville had a 7-4 record but a +23.46 adjusted efficiency margin in the December 15 snapshot. Pittsburgh had a stronger 10-1 record but a lower margin of +13.86. Louisville also had the highest average opponent Barthag in our schedule comparison at 0.7249 across 11 rated opponents. We would use the records to describe which games were won and the adjusted margin to compare performance against different schedules. The efficiency comparison suggests that Louisville's record understates its performance relative to Pittsburgh's. It does not prove the reason for the difference, and our own opponent average is a simpler measure than Torvik's published strength of schedule. The comparison is limited to 10 to 13 games per ACC team.

## Teamwork

Our notebook lists Mark Chernov as the owner of ratings and the crosswalk, Jun Seo Lee as the owner of ESPN extraction and box scores, and Michael Tague as the owner of the SQLite schema and queries. The API was initially assigned to the whole team. We have now assigned Jun Seo to own the API and Michael to make and verify the required chart from the published API. Michael's independent chart run is still pending. With another week, we would agree on those handoffs earlier and leave more time for another teammate to test the results. We would also begin saving ratings earlier and keep a shared list of changes to data sources, because our first saved snapshot is December 10 and Question 6 can test only 15 games through December 14. Each member needs to add their own experience of the handoffs and identify one change they would make to the division of work.
