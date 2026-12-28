"""Quarterly launch brief. An AI model writes the text, but it may not write a number, a country or a verdict itself.
It uses named slots; code checks the draft and fills the slots from the database.

  python brief.py facts CA 3                       facts and instructions
  python brief.py check CA 3 briefs/off_track.txt  check a draft and fill it in
  python brief.py write CA 3                       ask a model for the draft (needs ANTHROPIC_API_KEY)
"""
import json, os, re, sys, duckdb
RED, JUDGE_FROM = 0.9, 3   # an alert needs 14 months of data: before that, good launches look the same as Canada
con = duckdb.connect("launch.duckdb", read_only=True)
Q = con.sql("select * from main.launch_quarters where role in ('new launch','second start','closed') and quarters_after_base between 0 and 4").df()
NAMES = [r[0] for r in con.sql("select country from main.countries").fetchall()]

def facts(geo, q):
    r = Q[(Q.geo == geo) & (Q.quarters_after_base == q)].iloc[0]
    others = Q[(Q.geo != geo) & (Q.role != "closed") & (Q.quarters_after_base == q)].growth_adjusted
    g = r.growth_adjusted; n = int((others < g).sum())
    status = "too early to judge" if q < JUDGE_FROM else "off track" if g < RED else "on track"
    return {"market": r.country, "months_open": f"month {int(r.first_month_number)} to {int(r.first_month_number) + 2}", "search_level": f"{r.level:.1f}", "change_since_base": "level with its starting size" if q == 0 else f"{abs(g - 1):.0%} {'below' if g < 1 else 'above'} its starting size",
            "place_among_launches": (f"stronger than {n} of the {len(others)} other launches at the same age" if n else f"the weakest of all {len(others) + 1} launches at the same age"), "status": status, "alert_line": f"{1 - RED:.0%} below the starting size"}

RULES = """Write a short quarterly brief on one launch market for the marketplace planning team: where it stands, how it compares, what to check next.
Use the slots in curly brackets for every number, market name, direction and verdict. Never type a digit, a number word, a country, or words such as up, down, better or worse.
The data shows searches, not sales, and never a cause. Ask questions instead of giving reasons. You must use {market}, {change_since_base}, {place_among_launches} and {status}."""
MUST = ["market", "change_since_base", "place_among_launches", "status"]
WORDS = {"number word": r"\b(one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|half|third|quarter of|double[ds]?|triple[ds]?|twice|most|majority)\b",
         "direction word": r"\b(up|down|higher|lower|above|below|rose|rise[ns]?|rising|fell|fall(s|ing|en)?|grew|grow(s|ing|n)?|drop(s|ped|ping)?|increas\w+|decreas\w+|declin\w+|better|worse|ahead|behind|strong\w*|weak\w*)\b",
         "verdict typed by hand": r"\b(on track|off track|success\w*|fail\w*|healthy|safe)\b", "claims a cause": r"\b(because|due to|caus(e|es|ed|ing)|driven by|thanks to|led to|as a result|explain(s|ed)?)\b"}
def check(draft, f):
    slots = re.findall(r"\{([^{}]*)\}", draft); text = re.sub(r"\{[^{}]*\}", " ", draft)
    bad = [f"unknown slot: {s}" for s in slots if s not in f] + [f"missing slot: {m}" for m in MUST if m not in slots]
    if re.search(r"[0-9%]", text): bad.append("typed number: " + " ".join(re.findall(r"\S*[0-9%]\S*", text)))
    if re.search(r"[{}]", text): bad.append("broken slot")
    for k, rx in WORDS.items():
        m = re.search(rx, text, re.I)
        if m: bad.append(f"{k}: {m.group(0)}")
    bad += [f"country typed by hand: {n}" for n in NAMES if n in text]
    return bad
def fill(d, f): return re.sub(r"\{(\w+)\}", lambda m: f[m.group(1)], d)
def draft_for(f): return open("briefs/" + f["status"].replace(" ", "_") + ".txt").read().strip()
def ask_model(f):
    import anthropic
    return anthropic.Anthropic().messages.create(model=os.environ.get("BRIEF_MODEL", "claude-haiku-5-5"), max_tokens=600, messages=[{"role": "user", "content": RULES + "\n\nFacts:\n" + json.dumps(f, indent=1)}]).content[0].text
if __name__ == "__main__":
    what, geo, q = sys.argv[1], sys.argv[2], int(sys.argv[3]); f = facts(geo, q)
    if what == "facts": print(RULES + "\n" + json.dumps(f, indent=1)); sys.exit()
    d = open(sys.argv[4]).read().strip() if what == "check" else ask_model(f); bad = check(d, f)
    print("REJECTED\n- " + "\n- ".join(bad) if bad else fill(d, f)); sys.exit(bool(bad))
