"""How much does a launch grow in its second year? Three rules, each tested on launches it has not seen."""
import json, duckdb, numpy as np, pandas as pd
con = duckdb.connect("launch.duckdb", read_only=True)
Q = con.sql("select * from main.launch_quarters").df(); SEASON = con.sql("select month_number, factor from main.season order by 1").df().set_index("month_number").factor
OPEN = Q[Q.role.isin(["new launch", "second start"])]
def pack(q, col="growth"):
    return OPEN[(OPEN.quarters_after_base == q) & (OPEN.geo != "US")][["geo", "country", "start_month", "base_level", col]].rename(columns={col: "g"}).reset_index(drop=True)
def fit(p): b, a = np.polyfit(np.log(p.base_level), np.log(p.g), 1); return lambda x: float(np.exp(a + b * np.log(x)))
RULES = {"No growth": lambda p, x: 1.0, "Typical growth of the others": lambda p, x: p.g.median(),
         "Typical size of the others": lambda p, x: (p.g * p.base_level).median() / x, "Growth by starting size": lambda p, x: fit(p)(x)}
def leave_one_out(p):
    r = pd.DataFrame({n: [f(p.drop(i), p.base_level[i]) / p.g[i] - 1 for i in p.index] for n, f in RULES.items()}); r.index = p.geo; return r
def in_time_order(p):
    """Only launches whose second year was finished before the base period of the launch being forecast."""
    out = {}
    for i in p.index:
        known = p[(p.start_month + pd.DateOffset(months=19)) <= p.start_month[i] + pd.DateOffset(months=7)]
        if len(known) >= 4: out[p.geo[i]] = {n: f(known, p.base_level[i]) / p.g[i] - 1 for n, f in RULES.items()}
    return pd.DataFrame(out).T
if __name__ == "__main__":
    p = pack(4); L = leave_one_out(p); T = in_time_order(p); us = float(Q[(Q.geo == "US") & (Q.quarters_after_base == 0)].base_level.iloc[0]); us_adj = float(Q[(Q.geo == "US") & (Q.quarters_after_base == 0)].level_adjusted.iloc[0])
    corr = float(np.corrcoef(np.log(p.base_level), np.log(p.g))[0, 1]); g = fit(p)(us); e = 1 / (1 + L["Growth by starting size"])  # actual / forecast
    rng = [float(g * e.min()), float(g * e.max())]
    print(len(p), "launches; correlation", round(corr, 3)); print(L.abs().mean().round(3).to_dict(), "worst", L.abs().max().round(3).to_dict()); print("time order", len(T), T.abs().mean().round(3).to_dict(), list(T.index))
    print("US", round(us, 2), "x", round(g, 3), "=", round(us * g, 1), "range", [round(x, 2) for x in rng])
    # the same answer with other choices
    alt = {}
    m = Q[(Q.role != "closed") & (Q.role != "long open") & (Q.geo != "US") & (Q.quarters_after_base == 4)][["geo", "base_level", "growth"]].rename(columns={"growth": "g"}); alt["with Germany and Austria (merged sites)"] = fit(m)(us)
    n = OPEN[(OPEN.role == "new launch") & (OPEN.quarters_after_base == 4)][["base_level", "growth"]].rename(columns={"growth": "g"}); alt["only brand new markets"] = fit(n)(us)
    alt["season taken out"] = fit(pack(4, "growth_adjusted"))(us)
    C = con.sql("select geo, month_number, level from main.launch_curve where role in ('new launch','second start') and geo <> 'US'").df().pivot(index="month_number", columns="geo", values="level")
    for s in (3, 4, 6, 7):
        b, y = C.loc[s:s + 2], C.loc[s + 12:s + 14]; ok = [c for c in C if y[c].notna().all()]; alt[f"start {abs(5 - s)} month(s) {'earlier' if s > 5 else 'later'} for the US"] = fit(pd.DataFrame({"base_level": b[ok].mean(), "g": y[ok].mean() / b[ok].mean()}))(us)
    print({k: round(v, 2) for k, v in alt.items()})
    # quarterly path for 2027, with the season put back
    path = []
    for q, months in enumerate(((1, 2, 3), (4, 5, 6), (7, 8, 9), (10, 11, 12)), 1):
        k = pack(q, "growth_adjusted"); r = leave_one_out(k)["Growth by starting size"]; f = SEASON.loc[list(months)].mean(); grow = fit(k)(us)
        path.append({"quarter": f"Q{q} 2027", "growth_adjusted": grow, "level": us_adj * grow * f, "error": float(r.abs().mean()), "red_line": us_adj * .9 * f if q >= 3 else None, "lowest_open": float(k.g.min()), "highest_open": float(k.g.max())})
    path[3].update(growth_adjusted=g, level=us * g, error=float(L["Growth by starting size"].abs().mean()))  # same season as the base, so no adjustment is needed
    ca = {int(r.quarters_after_base): float(r.growth_adjusted) for r in Q[Q.geo == "CA"].itertuples()}
    print(pd.DataFrame(path).round(2).to_string()); print("Canada", {k: round(v, 2) for k, v in ca.items()})
    pq = pd.concat([pack(q, "growth_adjusted").set_index("geo").g.rename(q) for q in (1, 2, 3, 4)], axis=1); print("open launches under 0.9:", {q: list(pq.index[pq[q] < .9]) for q in pq})
    json.dump({"n": len(p), "corr": corr, "us_base": us, "us_growth": g, "us_target": us * g, "us_range": [us * x for x in rng], "growth_range": rng, "errors": {k: float(v) for k, v in L.abs().mean().items()}, "worst": {k: float(v) for k, v in L.abs().max().items()},
        "time_order": {"n": len(T), "errors": {k: float(v) for k, v in T.abs().mean().items()}}, "alternatives": alt, "path": path, "canada": ca, "points": p.drop(columns="start_month").to_dict("records")}, open("forecast.json", "w"), indent=1, default=float)
