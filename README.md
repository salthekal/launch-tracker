# Is Vinted's US launch on track?

Vinted's CEO said that next year's profit depends on whether the US test works. This project uses 14 earlier Vinted launches to set a fair US target for 2027, a warning line, and a list of places to look first.

**Live page:** https://salmanaboud.com/launch-tracker/

The page is interactive: play the launch race, leave launches out and refit the forecast in the browser, move through the US map week by week, and test any 2027.

## What it found
- **So far, yes.** At the same age, 9 of 14 earlier launches were smaller for their country.
- **The bigger a launch starts, the less it grows in its second year** (correlation -0.89). Tested on launches it had not seen, this rule misses by 14% on average. Assuming no growth misses by 44%.
- **Fair target for the US:** 1.57 times today's level by Q4 2027. Seven other ways to choose the data give 1.53 to 1.60.
- **Warning line:** all 14 launches that stayed open were above it in months 14 to 19. Canada, which was closed, was under it more than a year before the closure was announced.
- **Demand moved.** New York went from number 3 in February 2026 to number 42 of 51 in December. West Virginia, Mississippi and Kentucky lead now.

## How it works
| Step | File |
|---|---|
| Load the raw files | `load.py` |
| One scale for all countries, season, launch start, launch curves, US states (dbt, SQL, 23 data tests) | `dbt/` |
| Three forecast rules and a no-growth check, tested on unseen launches and in time order; the 2027 plan | `forecast.py` |
| Brief for any launch: AI writes the text, code fills in and checks every number, country and verdict | `brief.py`, `test_brief.py` |
| Build the page | `build.py`, `page.html` |
| Recompute 19 results from the raw files with separate code | `recheck.py` |

## Run it
```
pip install -r requirements.txt
python load.py
cd dbt && DBT_PROFILES_DIR=. dbt build && cd ..
python forecast.py && python test_brief.py && python build.py && python recheck.py
```
To let a model write the brief: `pip install anthropic`, set `ANTHROPIC_API_KEY`, then `python brief.py write CA 3`. The drafts here were written by Claude in a chat and passed the same checker; the direct call has not been tested yet.

## Limits
- Searches are not sales. They followed the published US download estimates closely, but over only five months.
- 14 launches, all in Europe, and one closed market. The warning line was chosen after seeing the data.
- Vinted named a separate technical platform as the reason for closing Canada, not weak demand.
- The model runs on DuckDB. A Snowflake profile is included but has not been run.

## Data
Google Trends (searches for "vinted", downloaded 28 December 2026); US Census Bureau (population 2025, median household income 2023). Independent project with public data only, not connected to Vinted.
