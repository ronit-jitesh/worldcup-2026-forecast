"""What has to happen for Portugal to win it? Conditional Monte Carlo."""
import numpy as np
from model import (TEAMS, FIXTURES, core_strength, sim_match,
                   HOME_ADV, ALT_PENALTY, FATIGUE_HIT, HEAT_W, HEAT_NEUTRAL,
                   LUCK_SIGMA, STAR_VOL, N_SIMS, RNG)

names = list(TEAMS)
luck = {t: RNG.normal(0, LUCK_SIGMA * (1 + TEAMS[t]["star_dep"] * STAR_VOL), N_SIMS) for t in names}
def pens(t): return np.full(N_SIMS, TEAMS[t]["pens"])

def strengths(fx):
    h, a = fx["home_team"], fx["away_team"]
    hn = fx["home_nation"]; hot = fx["hot"] == "1"; alt = fx["altitude"] == "1"; ft = fx["fatigued_team"]
    sh = core_strength(h) + luck[h]; sa = core_strength(a) + luck[a]
    if hn == h: sh += HOME_ADV
    if hn == a: sa += HOME_ADV
    if alt: sa -= ALT_PENALTY
    if hot:
        sh -= max(HEAT_NEUTRAL - TEAMS[h]["heat"], 0) * HEAT_W
        sa -= max(HEAT_NEUTRAL - TEAMS[a]["heat"], 0) * HEAT_W
    if ft == h: sh -= FATIGUE_HIT
    if ft == a: sa -= FATIGUE_HIT
    return h, a, sh, sa

r16 = {}
for fx in FIXTURES:
    h, a, sh, sa = strengths(fx)
    wh = sim_match(sh, sa, pens(h), pens(a))
    r16[fx["match_id"]] = (np.where(wh, h, a), np.where(wh, sh, sa))

def play(nx, sx, ny, sy):
    px = np.array([TEAMS[t]["pens"] for t in nx]); py = np.array([TEAMS[t]["pens"] for t in ny])
    w = sim_match(sx, sy, px, py)
    return np.where(w, nx, ny), np.where(w, sx, sy)

qf1 = play(*r16["89"], *r16["90"]); qf2 = play(*r16["93"], *r16["94"])
qf3 = play(*r16["91"], *r16["92"]); qf4 = play(*r16["95"], *r16["96"])
sf1 = play(*qf1, *qf2); sf2 = play(*qf3, *qf4)
champ, _ = play(*sf1, *sf2)

por = "Portugal"
beat_spain = r16["93"][0] == por
reach_qf   = beat_spain
reach_sf   = qf2[0] == por
reach_fin  = sf1[0] == por
win        = champ == por

n = N_SIMS
print(f"Portugal win title (overall):        {100*win.mean():.1f}%")
print(f"  ... reach QF (beat Spain):          {100*reach_qf.mean():.1f}%")
print(f"  ... reach semi-final:               {100*reach_sf.mean():.1f}%")
print(f"  ... reach final:                    {100*reach_fin.mean():.1f}%")
print()
print(f"IF Portugal beat Spain, title odds:   {100*win[beat_spain].mean():.1f}%")
print(f"IF Portugal reach the final, win it:  {100*win[reach_fin].mean():.1f}%")
print()
# who knocks Portugal out, among sims where they DON'T win the title
out = ~win
# find the round Portugal exits
exit_r16 = ~beat_spain
exit_qf  = beat_spain & ~reach_sf
exit_sf  = reach_sf & ~reach_fin
exit_fin = reach_fin & ~win
print("Where Portugal's run ends:")
print(f"  lose to Spain (R16):   {100*exit_r16.mean():.1f}%")
print(f"  lose in quarter-final: {100*exit_qf.mean():.1f}%")
print(f"  lose in semi-final:    {100*exit_sf.mean():.1f}%")
print(f"  lose the FINAL:        {100*exit_fin.mean():.1f}%")
