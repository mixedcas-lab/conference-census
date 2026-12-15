# Conference Census — Claude Code rules

Public site https://mixedcas-lab.github.io/conference-census/ (GitHub Pages, repo mixedcas-lab/conference-census).
Data: `data/src/*.csv` → `scripts/build_data.py` → `data/conferences.json`. Site: `index.html`, `app.js`, `style.css` (no build step).

- Never edit `data/conferences.json` by hand; run `python3 scripts/build_data.py` (on pylon: `~/venvs/work/bin/python`).
- CSV columns: `id,start,end,month,city_country,status,source_url,group`. Dates ISO (YYYY-MM-DD), local to the venue. No dates yet → empty start/end, usual `month`, status `tba`.
- A date or city goes in only with an official source (conference site, society page such as IEEE/ACM/ComSoc/CASS, or the official CFP). Aggregators (conferenceindex, wikicfp, myhuiban, clocate, showsbee …) are hints, never the source. Put the official URL in `source_url`.
- `city_country` is "City, Country" in English (USA, Korea, China, UK …). A new country also needs a line in `CONTINENT_OF` in `scripts/build_data.py`; a new conference needs its full name in `NAMES`.
- When you change `app.js` or `style.css`, bump `?v=` on both in `index.html`.
- Commits: `data: ...` / `site: ...`, directly on main. Push is done by `scripts/monthly_update.sh` or by hand from pylon (deploy key alias `github-conference-census`).
- Monthly job: cron on pylon, 15th 07:30 → `scripts/monthly_update.sh` → headless `claude -p` with `scripts/monthly_prompt.md`. Logs in `logs/` (git-ignored).
