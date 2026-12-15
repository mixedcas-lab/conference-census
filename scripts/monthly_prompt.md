Monthly check of the Conference Census data. Follow CLAUDE.md in this folder. Work only inside this folder.

How to read pages: search with WebSearch; to open an official page use WebFetch, and if WebFetch is not available use the Agent tool with subagent_type "web-fetch" (give it the URL and ask for the 2027 dates and city). Several web-fetch agents may run in parallel.
Coverage is required: check EVERY `tba` row, and spot-check at least 15 confirmed rows. Do not stop early.

Goal: bring `data/src/census.csv`, `ieee.csv`, `acm_ai.csv` and `extra.csv` up to date for the year in `YEAR` of `scripts/build_data.py`.

1. For every row with status `tba` (empty start), search for the official page of that year's edition. If the official site or the organizing society now gives dates and/or the city, fill `start`, `end`, `month`, `city_country`, set status `confirmed`, and put the official URL in `source_url`. If only the city is official, fill the city and keep dates empty and status `tba`.
2. For confirmed rows, spot-check about 15 of them (prefer those whose `source_url` is not the conference's own site, and those happening in the next 4 months). If the official site now shows different dates or a different city, correct the row and its URL.
3. Do not add or remove conferences. Do not touch any other file except `scripts/build_data.py` (only `CONTINENT_OF` / `NAMES` if a new country or name is needed).
4. Aggregator sites are hints only. Without an official source, leave the row as it is.
5. Run `~/venvs/work/bin/python scripts/build_data.py`. It must succeed. Do not commit or push; the wrapper script does that.
6. Finish by writing `logs/changes.txt`: one line per changed row as `ID: old -> new (URL)`, or the single line `no changes` if nothing changed. Then print the same text.
