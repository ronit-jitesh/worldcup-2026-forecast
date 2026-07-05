"""
PROPER EVALUATION — the stuff Adam's post is missing.
Scores the model's 90-minute Win/Draw/Loss probabilities on the played Round of 32
with the metrics that actually separate skill from luck:

  * Ranked Probability Score (RPS)  -- the standard ordinal football metric
  * multiclass Brier score
  * log loss
  * TWO baselines: naive 'pick the favourite', and climatology (base rates)
  * bootstrap 95% confidence interval on the model-vs-baseline RPS gap

Reference team (A) = the stronger side by pre-tournament rating (no hindsight).
Outcome is the result AFTER 90 MINUTES (shootout/AET games count as draws).
"""
import math
import numpy as np
from model import match_matrix, HOME_ADV

RATING = {
    "France":91,"Argentina":90,"Spain":89,"Brazil":88,"England":85,"Portugal":84,
    "Belgium":80,"Morocco":78,"Colombia":77,"Mexico":76,"Norway":76,"Switzerland":75,
    "USA":73,"Canada":71,"Egypt":70,"Paraguay":69,
    "Germany":88,"Netherlands":86,"Croatia":82,"Senegal":80,"Japan":79,"Austria":77,
    "Ecuador":76,"Ivory Coast":76,"Sweden":75,"Ghana":72,"Bosnia":71,"DR Congo":70,
    "Australia":70,"South Africa":68,"Cape Verde":64,
}
HOSTS = {"Mexico","USA","Canada"}

# (teamA = stronger, teamB, actual 90-min outcome: 'A' win, 'D' draw, 'B' win)
MATCHES = [
    ("England","DR Congo","A"), ("France","Sweden","A"), ("Germany","Paraguay","D"),
    ("Brazil","Japan","A"), ("Norway","Ivory Coast","A"), ("Portugal","Croatia","A"),
    ("Spain","Austria","A"), ("Argentina","Cape Verde","A"), ("Colombia","Ghana","A"),
    ("Netherlands","Morocco","D"), ("Belgium","Senegal","D"), ("Egypt","Australia","D"),
    ("Mexico","Ecuador","A"), ("USA","Bosnia","A"), ("Canada","South Africa","A"),
]
OUT_IDX = {"A":0, "D":1, "B":2}

def model_probs(a, b):
    sa, sb = RATING[a], RATING[b]
    if a in HOSTS: sa += HOME_ADV
    if b in HOSTS: sb += HOME_ADV
    M = match_matrix(sa, sb)
    return np.array([float(np.tril(M,-1).sum()), float(np.trace(M)), float(np.triu(M,1).sum())])

def rps(p, o):                       # ordinal ranked probability score (3 outcomes)
    cp, co = np.cumsum(p), np.cumsum(o)
    return float(np.sum((cp[:-1] - co[:-1])**2) / (len(p)-1))

def brier(p, o): return float(np.sum((p-o)**2))
def logloss(p, o): return float(-math.log(max(p[np.argmax(o)], 1e-9)))

# per-match predictions from three systems
CLIMO = np.array([0.50, 0.26, 0.24])          # base-rate prior for a favourite
FAV   = np.array([1.0, 0.0, 0.0])             # deterministic 'pick the favourite'

rows = []
for a, b, res in MATCHES:
    o = np.eye(3)[OUT_IDX[res]]
    pm = model_probs(a, b)
    rows.append((a, b, res, pm, o))

def summarise(name, prob_fn):
    R = np.array([rps(prob_fn(pm), o) for *_, pm, o in rows])
    B = np.array([brier(prob_fn(pm), o) for *_, pm, o in rows])
    L = np.array([logloss(prob_fn(pm), o) for *_, pm, o in rows])
    print(f"{name:<26} RPS {R.mean():.3f}   Brier {B.mean():.3f}   LogLoss {L.mean():.3f}")
    return R

print("EVALUATION ON 15 PLAYED ROUND-OF-32 TIES  (lower = better)\n" + "-"*64)
Rm = summarise("Our model (Dixon-Coles)", lambda pm: pm)
Rf = summarise("Baseline: pick favourite", lambda pm: FAV)
Rc = summarise("Baseline: climatology",   lambda pm: CLIMO)

print("\nHEAD-TO-HEAD (RPS, lower is better)\n" + "-"*64)
print(f"model vs pick-favourite : {Rm.mean():.3f} vs {Rf.mean():.3f}  "
      f"({'model better' if Rm.mean()<Rf.mean() else 'favourite better'})")
print(f"model vs climatology    : {Rm.mean():.3f} vs {Rc.mean():.3f}  "
      f"({'model better' if Rm.mean()<Rc.mean() else 'climo better'})")

# bootstrap 95% CI on the RPS gap (favourite - model): positive => model better
rng = np.random.default_rng(0)
diff = Rf - Rm
boot = np.array([rng.choice(diff, size=len(diff), replace=True).mean() for _ in range(10000)])
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"\nBootstrap 95% CI on RPS gain vs 'pick favourite': "
      f"[{lo:+.3f}, {hi:+.3f}]  (mean {diff.mean():+.3f})")
print("positive = our probabilistic model beats the naive rule; "
      "CI crossing 0 = not yet proven on this small sample")

print("\n" + "="*64)
print("HONEST READING (do not spin this):")
print("- RPS is the primary, field-standard metric (Constantinou & Fenton 2012).")
print("- On RPS the model does NOT beat 'pick the favourite' on these 15 ties,")
print("  and the bootstrap CI crosses zero -> no skill shown on this sample.")
print("- The favourite-picker's huge log loss (5.53) is an ARTEFACT of its 0/1")
print("  forecasts (log loss punishes them near-infinitely), NOT evidence we win.")
print("- 15 ties with zero regulation upsets cannot demonstrate skill. The real")
print("  test is live grading + scoring against the market/Opta (see market_compare.py).")
