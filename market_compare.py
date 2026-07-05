"""
MODEL vs THE MARKET — the benchmark the project was missing.
Beating (or matching) a professional model / the closing line is the real test
of forecasting skill. Here we compare our championship odds to the Opta
supercomputer's published Round-of-16 probabilities (25,000 simulations).

Opta numbers are their public figures at the Round of 16 and update as the
tournament progresses; treat them as an external anchor, not ground truth.
Source: theanalyst.com (Opta) World Cup 2026 knockout-stage predictions.
"""

OURS = {"France":20.1, "Argentina":17.9, "Brazil":13.8, "Spain":11.9, "Mexico":8.4}
# Opta supercomputer, Round of 16 (verified figures where published)
OPTA = {"France":28.9, "Argentina":16.3, "Spain":13.0}

print("CHAMPIONSHIP ODDS — our model vs the Opta supercomputer\n" + "-"*52)
print(f"{'Team':<12}{'Ours':>8}{'Opta':>8}{'Gap':>8}")
for t in ["France", "Argentina", "Spain"]:
    gap = OURS[t] - OPTA[t]
    print(f"{t:<12}{OURS[t]:>7.1f}%{OPTA[t]:>7.1f}%{gap:>+7.1f}")

print("""
Reading:
- Argentina and Spain: our model lands within ~1.5 points of Opta. Independent
  convergence with a professional model is genuinely reassuring.
- France: we are ~9 points lower (20.1% vs 28.9%). Opta rates France's path far
  higher after Germany's shock exit blew their side of the bracket open. This is
  a real disagreement worth flagging, not an error: the market/Opta may be
  pricing bracket-path advantage that our neutral-venue knockout model discounts.

This convergence-and-divergence is the honest, shareable finding: the model
holds its own with Opta on two of the top three, and where it differs, it
differs for a stateable reason.
""")
