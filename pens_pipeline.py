"""
DETERMINISTIC 'penalty rule' pipeline.
Rule per match:
  * if P(draw after 90) > 25%  -> treat as a TIE, penalty shootout decides it
        winner = higher penalty rating  (equal pens -> regulation favourite)
  * else                        -> regulation favourite advances
Applied every round: R16 -> QF -> SF -> Final.
QF onward = neutral venue (diaspora already baked into core strength).
"""
import numpy as np
from model import core_strength, apply_context, match_matrix, TEAMS, FIXTURES

DRAW_CUT = 0.25

def decide(home, away, *, home_nation=None, altitude=False, hot=False, fatigued="none", label=""):
    sh = apply_context(home, core_strength(home), home_nation=home_nation,
                       hot=hot, fatigued=(fatigued == home))
    sa = apply_context(away, core_strength(away), home_nation=home_nation,
                       altitude_penalty=altitude, hot=hot, fatigued=(fatigued == away))
    M = match_matrix(sh, sa)
    p_draw = float(np.trace(M))
    p_home = float(np.tril(M, -1).sum())
    p_away = float(np.triu(M, 1).sum())
    reg_fav = home if p_home >= p_away else away
    ph, pa = TEAMS[home]["pens"], TEAMS[away]["pens"]

    if p_draw > DRAW_CUT:
        if   ph > pa: win = home
        elif pa > ph: win = away
        else:         win = reg_fav
        how = f"TIE {p_draw*100:.0f}% -> PENS ({ph:.0f} v {pa:.0f})"
    else:
        win = reg_fav
        how = f"reg {p_draw*100:.0f}% -> favourite"
    print(f"{label:5} {home:>11} v {away:<11}  {how:<26} => {win}")
    return win

print("ROUND OF 16")
r16 = {}
for fx in FIXTURES:
    r16[fx["match_id"]] = decide(
        fx["home_team"], fx["away_team"],
        home_nation=None if fx["home_nation"] == "none" else fx["home_nation"],
        altitude=fx["altitude"] == "1", hot=fx["hot"] == "1",
        fatigued=fx["fatigued_team"], label=fx["match_id"])

print("\nQUARTER-FINALS (neutral)")
qf1 = decide(r16["89"], r16["90"], label="QF1")
qf2 = decide(r16["93"], r16["94"], label="QF2")
qf3 = decide(r16["91"], r16["92"], label="QF3")
qf4 = decide(r16["95"], r16["96"], label="QF4")

print("\nSEMI-FINALS")
sf1 = decide(qf1, qf2, label="SF1")
sf2 = decide(qf3, qf4, label="SF2")

print("\nFINAL (MetLife)")
champ = decide(sf1, sf2, label="FIN")
print(f"\n>>> CHAMPION under the penalty rule: {champ} <<<")
