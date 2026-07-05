"""
Lock the Round of 16 forecast to a timestamped file BEFORE kickoff.
Fixes the 'revised-in-place bracket' problem: once written, never edited.
Reports modal scoreline as a PROBABILITY, not as a fact.
"""
import json, datetime, os
import numpy as np
from model import core_strength, apply_context, match_matrix, TEAMS, FIXTURES, PENS_EDGE

HERE = os.path.dirname(os.path.abspath(__file__))

def forecast(fx):
    h, a = fx["home_team"], fx["away_team"]
    hn = None if fx["home_nation"] == "none" else fx["home_nation"]
    sh = apply_context(h, core_strength(h), home_nation=hn, hot=fx["hot"]=="1",
                       fatigued=(fx["fatigued_team"] == h))
    sa = apply_context(a, core_strength(a), home_nation=hn, altitude_penalty=fx["altitude"]=="1",
                       hot=fx["hot"]=="1", fatigued=(fx["fatigued_team"] == a))
    M = match_matrix(sh, sa)
    p_home = float(np.tril(M,-1).sum()); p_draw = float(np.trace(M)); p_away = float(np.triu(M,1).sum())
    i, j = np.unravel_index(np.argmax(M), M.shape)
    modal_p = float(M[i, j])
    e = 0.5 + max(min((TEAMS[h]["pens"] - TEAMS[a]["pens"]) * PENS_EDGE, 0.18), -0.18)
    adv_h = p_home + p_draw * e
    return {
        "home": h, "away": a,
        "p_home_win_90": round(p_home, 3),
        "p_draw_90": round(p_draw, 3),
        "p_away_win_90": round(p_away, 3),
        "advance_home": round(adv_h, 3),
        "advance_away": round(1 - adv_h, 3),
        "modal_scoreline": f"{h} {i}-{j} {a}",
        "modal_scoreline_prob": round(modal_p, 3),
        "goes_to_shootout_risk": round(p_draw, 3),
    }

payload = {
    "model": "Dixon-Coles + 7-feature scorecard + Monte Carlo",
    "locked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "note": "Pre-kickoff Round of 16 forecast. Not revised after this timestamp. Scorelines are modal (most-likely), reported with their probability mass, not as point facts.",
    "round_of_16": [forecast(fx) for fx in FIXTURES],
}

path = os.path.join(HERE, f"predictions_R16_LOCKED.json")
with open(path, "w") as f:
    json.dump(payload, f, indent=2)

print(f"LOCKED at {payload['locked_at_utc']}")
print(f"-> {path}\n")
for m in payload["round_of_16"]:
    print(f"{m['home']:>11} v {m['away']:<11}  advance {int(100*m['advance_home'])}/{int(100*m['advance_away'])}  "
          f"| shootout risk {int(100*m['goes_to_shootout_risk'])}%  "
          f"| modal {m['modal_scoreline']} (only {int(100*m['modal_scoreline_prob'])}% likely)")
