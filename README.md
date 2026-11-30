# mcss-25-26-ELA_Results

Group totals for McIntosh County Schools' 2025-26 Georgia Milestones ELA results, with 2024-25 comparisons.

**View the dashboard:** https://arosenbaum993.github.io/mcss-25-26-ELA_Results/ (public web page, no sign-in needed)

The same dashboard also lives in Claude: https://claude.ai/artifact/3v9ZB18nu24XC8ZUJKMWB6 (opens for people it has been shared with)

**No student-level data belongs here.** Names, student IDs, and birth dates stay out. The `raw/` folder is ignored by git for that reason.

- `workbook/` - one Excel workbook of totals for every school and grade: achievement levels, year over year, matched students, domains, writing, and MCA Lexile.
- `dashboard/` - the source for the "MCSS ELA Milestones 2025-26" Claude dashboard: the page (`index.html`), its script (`app.js`), its colors and type (`look.json`), and the data files it reads (`data/`). This copy runs inside Claude's dashboard.
- `docs/` - the standalone website copy of the dashboard that GitHub Pages serves. It is one file, `docs/index.html`, built from `dashboard/` by `analysis/08_build_site.py`. Do not edit it by hand; change `dashboard/` and rebuild.
- `analysis/` - the scripts that calculate every number. With the roster and longitudinal files placed in `raw/`, `analysis/run_all.sh` rebuilds the dashboard data and the workbook.

2025-26 was the first year of the new ELA test. Achievement levels and scale scores are not compared across years; Lexile and growth percentile are.
