"""
BACKTEST — validate the model on the already-played Round of 32.
Honest rules:
  * uses PRE-TOURNAMENT base ratings only (no form/xG from the games being tested = no hindsight)
  * host nations get home advantage; draws resolved by penalty ability
  * reports favourite hit-rate + Brier score (probabilistic accuracy)
"""
import math
import numpy as np
from model import match_matrix, PENS_EDGE, HOME_ADV

# pre-tournament strength priors (advancers + their R32 opponents)
RATING = {
    "France":91,"Argentina":90,"Spain":89,"Brazil":88,"England":85,"Portugal":84,
    "Belgium":80,"Morocco":78,"Colombia":77,"Mexico":76,"Norway":76,"Switzerland":75,
    "USA":73,"Canada":71,"Egypt":70,"Paraguay":69,
    "Germany":88,"Netherlands":86,"Croatia":82,"Senegal":80,"Japan":79,"Austria":77,
    "Ecuador":76,"Ivory Coast":76,"Sweden":75,"Ghana":72,"Bosnia":71,"DR Congo":70,
    "Australia":70,"South Africa":68,"Cape Verde":64,
}
PENS = {  # penalty-shootout ability
    "Argentina":9,"Morocco":8,"Paraguay":8,"Egypt":7,"Brazil":7,"Portugal":7,
    "Netherlands":5,"Germany":6,"Australia":6,"England":5,
}
def pens(t): return PENS.get(t, 6)

HOSTS = {"Mexico", "USA", "Canada"}

# (teamA, teamB, actual_winner, went_to_pens)
MATCHES = [
    ("Mexico","Ecuador","Mexico",False),
    ("England","DR Congo","England",False),
    ("France","Sweden","France",False),
    ("Paraguay","Germany","Paraguay",True),
    ("Brazil","Japan","Brazil",False),
    ("Norway","Ivory Coast","Norway",False),
    ("Portugal","Croatia","Portugal",False),
    ("Spain","Austria","Spain",False),
    ("USA","Bosnia","USA",False),
    ("Belgium","Senegal","Belgium",False),   # AET
    ("Argentina","Cape Verde","Argentina",False),
    ("Egypt","Australia","Egypt",True),
    ("Colombia","Ghana","Colombia",False),
    ("Canada","South Africa","Canada",False),
    ("Morocco","Netherlands","Morocco",True),
]

def prob(a, b):
    sa, sb = RATING[a], RATING[b]
    if a in HOSTS: sa += HOME_ADV       # host played at home in R32
    if b in HOSTS: sb += HOME_ADV
    M = match_matrix(sa, sb)
    pa = np.tril(M, -1).sum(); pd = np.trace(M); pb = np.triu(M, 1).sum()
    e = 0.5 + max(min((pens(a) - pens(b)) * PENS_EDGE, 0.18), -0.18)
    return pa + pd * e, pb + pd * (1 - e)

correct = 0; brier = 0.0
print(f"{'Match':<28}{'Model favourite':<22}{'Actual':<12}{'p(fav)':>7}  result")
print("-" * 82)
for a, b, winner, pk in MATCHES:
    pa, pb = prob(a, b)
    fav, pf = (a, pa) if pa >= pb else (b, pb)
    hit = fav == winner
    correct += hit
    # Brier vs actual winner (from team A's perspective)
    y = 1.0 if winner == a else 0.0
    brier += (pa - y) ** 2
    tag = "OK" if hit else ("UPSET" + (" (pens)" if pk else ""))
    print(f"{a+' v '+b:<28}{fav+f' ({100*pf:.0f}%)':<22}{winner:<12}{100*pf:6.0f}%  {tag}")

n = len(MATCHES)
print("-" * 82)
print(f"Favourite hit-rate : {correct}/{n} = {100*correct/n:.0f}%")
print(f"Brier score        : {brier/n:.3f}   (0 = perfect, 0.25 = coin-flip)")
misses = [(a,b) for a,b,w,pk in MATCHES if (prob(a,b)[0]>=prob(a,b)[1]) != (w==a)]
pens_misses = [m for m in MATCHES if m[3] and ((prob(m[0],m[1])[0]>=prob(m[0],m[1])[1]) != (m[2]==m[0]))]
print(f"Misses that went to penalties: {len(pens_misses)} of {n-correct}")
