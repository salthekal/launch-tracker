from brief import *
good = open("briefs/off_track.txt").read(); f = facts("CA", 3)
PLANTED = {"typed number": good + " Sales are 12% off.", "typed date": good + " See May 2027.", "number word": good + " We lost half of our buyers.", "vague share": good + " This is the majority.", "own direction": good + " Buyers grew.", "soft direction": good + " The position is weaker.",
 "own verdict": good.replace("{status}", "on track"), "hidden verdict": good + " The market is healthy.", "wrong country": good.replace("{market}", "Italy", 1), "extra country": good + " Portugal did the same.", "invented slot": good + " Margin is {margin}.", "misspelled slot": good.replace("{alert_line}", "{alert_lin}"),
 "cause": good + " This happened because of fees.", "soft cause": good + " Shipping led to this.", "comparison left out": good.replace("That is {place_among_launches}.", ""), "broken slot": good + " {status"}
def run():
    caught = {k: check(v, f) for k, v in PLANTED.items()}
    clean = [(g, q) for g, q in zip(Q.geo, Q.quarters_after_base) if check(draft_for(facts(g, q)), facts(g, q))]
    return caught, clean, len(Q)
if __name__ == "__main__":
    c, w, n = run()
    for k, v in c.items(): print("caught" if v else "MISSED", "|", k, "|", "; ".join(v))
    print(f"{sum(map(bool, c.values()))} of {len(c)} planted mistakes caught; {n - len(w)} of {n} real briefs pass"); assert all(c.values()) and not w
