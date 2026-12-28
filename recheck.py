"""Recomputes the main results from the raw files with pandas only. No dbt and no shared code."""
import json, math
import numpy as np, pandas as pd
D = json.loads(open("docs/index.html").read().split("const D=")[1].split(",$=i")[0]); F = D["f"]; ok = []
def same(n, a, b, tol=1e-6): ok.append(abs(a - b) <= tol * max(1, abs(b))); print("ok  " if ok[-1] else "DIFF", n, round(a, 4), round(b, 4))
m = pd.read_csv("data/country_months.csv").pivot(index="date", columns="geo", values="value").astype(float); c = pd.read_csv("dbt/seeds/countries.csv", keep_default_na=False).set_index("geo")
lev = m / m.iloc[-2:].mean() * c.search_index
start = {}
for g in lev:
    for i in range(12, len(lev) - 1):
        b = lev[g].iloc[i - 12:i].mean()
        if lev[g].iloc[i] >= 3 * b and lev[g].iloc[i + 1] >= 2.5 * b and lev[g].iloc[i] >= (.5 if g == "CA" else 3): start[g] = i; break
def w(g, a): i = start[g] + a - 1; return lev[g].iloc[i:i + 3].mean()
P = {p["geo"]: p for p in F["points"]}; G = sorted(P); x = np.log([w(g, 5) for g in G]); y = np.log([w(g, 17) / w(g, 5) for g in G])
same("number of launches", len(G), F["n"]); same("largest gap in any launch growth", max(abs(math.exp(v) - P[g]["g"]) for g, v in zip(G, y)), 0)
same("correlation", np.corrcoef(x, y)[0, 1], F["corr"]); A = np.c_[np.ones(len(x)), x]; k = np.linalg.lstsq(A, y, rcond=None)[0]; u = w("US", 5)
same("US size now", u, F["us_base"]); same("US growth", math.exp(k[0] + k[1] * math.log(u)), F["us_growth"]); same("US target", u * math.exp(k[0] + k[1] * math.log(u)), F["path"][3]["level"])
e = []
for j in range(len(x)):
    z = np.arange(len(x)) != j; q = np.linalg.lstsq(A[z], y[z], rcond=None)[0]; e.append(abs(math.exp(A[j] @ q - y[j]) - 1))
same("average error", np.mean(e), F["errors"]["Growth by starting size"]); same("worst error", max(e), F["worst"]["Growth by starting size"]); same("error with no growth", np.mean(np.abs(np.exp(-y) - 1)), F["errors"]["No growth"])
fac = []
for g in ("FR", "LT", "PL", "CZ", "BE"):
    s = lev[g]; r = {}
    for i in range(48, len(s) - 9): r.setdefault(int(s.index[i][5:7]), []).append(s.iloc[i] / ((s.iloc[i - 5:i + 7].mean() + s.iloc[i - 6:i + 6].mean()) / 2))
    fac.append([np.median(r[t]) for t in range(1, 13)])
S = np.median(fac, axis=0); S = S / S.mean()
def wa(g, a): i = start[g] + a - 1; return np.mean([lev[g].iloc[t] / S[int(lev.index[t][5:7]) - 1] for t in range(i, i + 3)])
for q in (1, 2, 3, 4): same(f"Canada step {q}", wa("CA", 5 + 3 * q) / wa("CA", 5), F["canada"][str(q)])
same("open launches under the line", sum(wa(g, 5 + 3 * q) / wa(g, 5) < .9 for g in G for q in (3, 4)), 0); same("warning line Q3", wa("US", 5) * .9 * S[6:9].mean(), F["path"][2]["red_line"])
t = pd.read_csv("dbt/seeds/us_states.csv"); n = (t.population * t.search_index).sum() / t.population.sum()
same("gain from lagging states", ((n - t.search_index).clip(lower=0) * t.population).sum() / (n * t.population.sum()), sum(s["gain_if_average"] for s in D["states"]))
same("income rank correlation", t.median_income.rank().corr(t.search_index.rank()), -.75, .02)
h = pd.read_csv("data/us_weeks.csv"); h = h[h.geo.str.startswith("US-")].pivot(index="date", columns="geo", values="value"); h.columns = [v[3:] for v in h.columns]; sl = h / h.iloc[-5:].mean() * t.set_index("state_code").search_index
for mo in ("02", "12"):
    a = sl[sl.index.str.startswith("2026-" + mo)].mean(); same(f"New York place, month {mo}", a.round(9).rank(ascending=False, method="min").NY, next(r["rank"] for r in D["months"] if r["state_code"] == "NY" and r["month"] == int(mo)))
print(f"{sum(ok)} of {len(ok)} match"); assert all(ok)
