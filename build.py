"""Collects every result into one page: docs/index.html"""
import json, duckdb
from brief import Q, facts, fill, check, draft_for
from test_brief import run, PLANTED
con = duckdb.connect("launch.duckdb", read_only=True)
def rows(q): return json.loads(con.sql(q).df().to_json(orient="records", date_format="iso"))
caught, wrong, n = run(); assert not wrong
q = json.loads(Q.assign(start=Q.start_month.astype(str).str[:7])[["geo", "country", "role", "start", "quarters_after_base", "level", "growth_adjusted"]].to_json(orient="records"))
for r in q: r["brief"] = fill(draft_for(facts(r["geo"], r["quarters_after_base"])), facts(r["geo"], r["quarters_after_base"])); r["status"] = facts(r["geo"], r["quarters_after_base"])["status"]
data = {"f": json.load(open("forecast.json")), "q": q, "states": rows("select * from main.state_summary order by level_now desc"),
  "months": rows("with m as (select state_code, extract(month from week) as month, avg(level) as level, any_value(population) as population from main.state_level where week >= '2026-02-01' group by 1, 2) select state_code, cast(month as int) as month, level, level * sum(population) over (partition by month) / sum(level * population) over (partition by month) as ratio, rank() over (partition by month order by level desc) as rank from m"),
  "curves": rows("select geo, month_number as n, round(level_adjusted, 2) as v from main.launch_curve where role in ('new launch', 'second start', 'closed') and month_number <= 25 order by 1, 2"), "season": [round(float(x), 4) for x in con.sql("select factor from main.season order by month_number").df().factor],
  "weeks": rows("select state_code as s, strftime(week, '%Y-%m-%d') as w, round(level, 1) as v from main.state_level where week >= '2026-01-04' order by 1, 2"),
  "planted": len(PLANTED), "caught": sum(map(bool, caught.values())), "briefs": n}
page = open("page.html").read().replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))); open("docs/index.html", "w").write(page); print(len(page))
