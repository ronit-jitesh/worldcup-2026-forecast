"""Match-by-match 'chalk' walk to a champion (model v2). QF+ = neutral venue."""
from model import advance_probs, FIXTURES

def tie(home, away, *, home_nation=None, altitude=False, hot=False,
        fatigued_team="none", label=""):
    ph, pa = advance_probs(home, away, home_nation=home_nation,
                           altitude_penalty=altitude, hot=hot,
                           fatigued_team=fatigued_team)
    win = home if ph >= pa else away
    print(f"{label:5} {home:>11} {100*ph:4.0f}% - {100*pa:<4.0f}% {away:<11} "
          f"=> {win} ({100*max(ph,pa):.0f}%)")
    return win

print("ROUND OF 16")
r16 = {}
for fx in FIXTURES:
    r16[fx["match_id"]] = tie(
        fx["home_team"], fx["away_team"],
        home_nation=None if fx["home_nation"] == "none" else fx["home_nation"],
        altitude=fx["altitude"] == "1", hot=fx["hot"] == "1",
        fatigued_team=fx["fatigued_team"], label=fx["match_id"])

print("\nQUARTER-FINALS (neutral)")
qf1 = tie(r16["89"], r16["90"], label="QF1")
qf2 = tie(r16["93"], r16["94"], label="QF2")
qf3 = tie(r16["91"], r16["92"], label="QF3")
qf4 = tie(r16["95"], r16["96"], label="QF4")

print("\nSEMI-FINALS")
sf1 = tie(qf1, qf2, label="SF1")
sf2 = tie(qf3, qf4, label="SF2")

print("\nFINAL (MetLife)")
champ = tie(sf1, sf2, label="FIN")
print(f"\n>>> PREDICTED CHAMPION: {champ} <<<")
