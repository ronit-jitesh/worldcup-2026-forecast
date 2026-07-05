"""Probability each Round of 16 tie is LEVEL after 90 min (-> extra time / pens)."""
import numpy as np
from model import (core_strength, apply_context, match_matrix, FIXTURES, TEAMS, PENS_EDGE)

def analyse(fx):
    h, a = fx["home_team"], fx["away_team"]
    hn = None if fx["home_nation"] == "none" else fx["home_nation"]
    hot = fx["hot"] == "1"; alt = fx["altitude"] == "1"
    ft = fx["fatigued_team"]
    sh = apply_context(h, core_strength(h), home_nation=hn, hot=hot, fatigued=(ft == h))
    sa = apply_context(a, core_strength(a), home_nation=hn, altitude_penalty=alt,
                       hot=hot, fatigued=(ft == a))
    M = match_matrix(sh, sa)
    p_draw = np.trace(M)
    # most likely single scoreline
    i, j = np.unravel_index(np.argmax(M), M.shape)
    # who wins the shootout if it goes there
    e = 0.5 + max(min((TEAMS[h]["pens"] - TEAMS[a]["pens"]) * PENS_EDGE, 0.18), -0.18)
    pens_fav = h if e >= 0.5 else a
    return h, a, p_draw, (i, j), pens_fav, max(e, 1 - e)

rows = [analyse(fx) for fx in FIXTURES]
rows.sort(key=lambda r: -r[2])

print(f"{'Match':<26}{'Draw after 90':>14}{'Likely score':>14}{'Pens favours':>16}")
print("-" * 72)
for h, a, pd, (i, j), pf, pe in rows:
    print(f"{h+' v '+a:<26}{100*pd:12.0f}% {f'{h[:3]} {i}-{j} {a[:3]}':>14}"
          f"{f'{pf} ({100*pe:.0f}%)':>18}")
