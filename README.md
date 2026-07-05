# World Cup 2026 — Prediction Model

A probabilistic forecast of the 2026 FIFA World Cup, from the Round of 16 to the
final. Built by **Ronit Jitesh**.

Engine: a **Dixon-Coles adjusted Poisson goals model** (independent Poisson
marginals plus a low-score correction, `rho` — *not* a bivariate Poisson, which
uses a shared covariance term), wrapped in a **Monte Carlo** simulation of the
full remaining bracket (100,000 runs), with subjective feature adjustments
layered on top and an explicit **luck factor**.

> Headline: France are favourites at **20%** — which means the model gives a
> **77% chance the winner is someone else.** It reads as a four-way race
> (France, Argentina, Brazil, Spain) with **Mexico** as the standout dark horse.

---

## The prediction

**Most-likely champion: France** (edges Argentina 52–48 in the final at MetLife —
statistically a coin-flip; the split is well within noise).

### Championship probability (100,000 simulations)

| # | Team | Win Cup | Reach Final | Reach Semi |
|---|------|---------|-------------|------------|
| 1 | France | 20.1% | 34.7% | 55.8% |
| 2 | Argentina | 17.9% | 31.4% | 54.5% |
| 3 | Brazil | 13.8% | 24.8% | 43.2% |
| 4 | Spain | 11.9% | 22.0% | 39.8% |
| 5 | Mexico | 8.4% | 16.5% | 31.4% |
| 6 | Portugal | 5.4% | 11.7% | 24.5% |
| 7 | Colombia | 3.9% | 9.4% | 22.1% |
| 8 | Morocco | 3.8% | 9.4% | 21.4% |

Tail: USA 3.7%, England 2.8%, Switzerland 2.0%, Canada 1.9%, Belgium 1.6%,
Norway 1.1%, Paraguay 0.9%, Egypt 0.6%.

### Round of 16 — who advances

| Match | Winner | Confidence | Goes to penalties? |
|-------|--------|-----------|--------------------|
| Canada v Morocco | Morocco | 57% | yes (26% draw) |
| Paraguay v France | France | 79% | no |
| Brazil v Norway | Brazil | 74% | no |
| Mexico v England | Mexico | 62% | yes (25% draw) |
| Portugal v Spain | Spain | 59% | yes (25% draw) |
| USA v Belgium | USA | 58% | yes (25% draw) |
| Argentina v Egypt | Argentina | 80% | no |
| Switzerland v Colombia | Colombia | 56% | yes (26% draw) |

### The road to the trophy (most-likely path)

```
Round of 16:  Morocco · France · Brazil · Mexico · Spain · USA · Argentina · Colombia
Quarter 1:    France 68%   over Morocco
Quarter 2:    Spain  68%   over USA
Quarter 3:    Brazil 58%   over Mexico     (Mexico's altitude edge gone at neutral venue)
Quarter 4:    Argentina 67% over Colombia
Semi 1:       France 54%   over Spain
Semi 2:       Argentina 52% over Brazil    (the real coin-flip)
FINAL:        France 52 – 48 Argentina  ->  CHAMPION: FRANCE
```

---

## The two-champion story

The winner depends on one modelling choice: how you resolve tight games.

- **Probabilistic model (default):** France — the stronger side, more likely to
  settle a game inside 90 minutes.
- **Penalty rule (tight games decided by shootout ability):** **Argentina** —
  because the late-stage matches cross a 25% draw threshold and go to shootouts,
  and Argentina have the best penalty rating in the field (9/10). Shootout kings
  win shootout tournaments.

Same data, same model, different tie-break philosophy, different winner. That
contrast is the most honest thing the project produces.

---

## The model

### Engine
- **Dixon-Coles adjusted Poisson.** Each team has an effective strength; a
  rating gap maps to expected goals for each side, modelled as two independent
  Poisson marginals with a low-score correction (`rho`) so 0-0, 1-0, 0-1, 1-1
  are handled realistically. (This is the Dixon-Coles correction, not a true
  bivariate Poisson — the two are different constructions.)
- **Monte Carlo.** The remaining bracket is played 100,000 times. Knockout draws
  are resolved by penalty ability. Championship odds are the share of runs each
  team wins.

### The 7 feature layers (with weights)

Weighting reflects a deliberate view: in this tournament, **manager and luck
matter most**, then big-player quality, then tactics, plus real contextual edges.

| Feature | Weight | What it captures |
|---------|--------|------------------|
| Manager | 25% | Pedigree, tournament nous, in-game changes |
| Luck / variance | 15% | Chaos dial (`LUCK_SIGMA`), widened per team by star-dependency |
| Squad & big-player form | 20% | Talent and whether the stars are firing |
| Form (last 5–10 + xG) | 15% | Momentum on underlying numbers, not reputation |
| Tactical matchup | 10% | Formation vs formation |
| Context | 15% | Altitude, travel, fatigue |

**Honest caveat on the scorecard (its biggest weakness).** These weights are
*subjective priors*, not learned from data, and the percentages are an
illustrative framing — in code the features are applied as additive rating
adjustments, not a literal weighted sum. Two real risks: (1) **double-counting** —
the Dixon-Coles ratings already encode team quality and recent form, so separate
"form" and "squad" adjustments can count the same signal twice; (2) a **"luck"
input is conceptually redundant** because variance is already produced by the
Monte Carlo. Treat the scorecard as a transparent *eye-test overlay* on top of
the statistical engine, not as a fitted model. The rigorous version would learn
these weights via regularised regression on a multi-season history and report
them; that is future work.

Additional structural features that make it non-generic:

- **Penalty ability** — decides every coin-flip tie.
- **Diaspora crowd** — the whole tournament is in the Americas, so Mexico,
  Argentina, Colombia and Brazil almost never play a true away game.
- **Altitude** — Mexico City sits at ~2,240m; visiting sides lose ~10–15%
  aerobic output.
- **Heat tolerance** — July in Houston/Dallas punishes Nordic sides (Norway).
- **Star dependency** — one-man teams (Norway/Haaland, Egypt/Salah,
  Portugal/Ronaldo) swing wider; their own luck variance is widened.
- **xG sustainability** — teams that scraped through on penalties regress;
  teams winning comfortably (Mexico, 0 goals conceded) are treated as
  sustainable.

---

## Validation — the part most posts skip

The model was **backtested on the already-played Round of 32** using
**pre-tournament ratings only** (no form/xG from the games being scored — no
hindsight), then scored with proper probabilistic metrics against baselines.

### Results on 15 played R32 ties

| System | RPS | Brier | Log loss |
|--------|-----|-------|----------|
| Our model (Dixon-Coles) | 0.177 | 0.550 | **0.935** |
| Baseline: pick the favourite | **0.133** | 0.533 | 5.526 |
| Baseline: climatology | 0.154 | 0.503 | 0.868 |

- **Favourite hit-rate: 13/15 (87%).** The only two misses (Paraguay over
  Germany, Morocco over Netherlands) **both went to penalty shootouts** — the
  one thing no model can predict.
- **Honest caveat:** on RPS, the model does **not** beat "just pick the
  favourite" (0.177 vs 0.133), and the bootstrap 95% CI on the gap,
  **[-0.159, +0.081]**, crosses zero. On 15 games with zero regulation upsets,
  a deterministic favourite-picker is nearly unbeatable — and 15 games is too
  small to claim skill. Saying so is the point.
- **On log loss the model looks far better (0.94 vs 5.53) — but that is not
  evidence of skill.** The favourite-picker's catastrophic log loss is an
  *artefact* of assigning 0/1 probabilities, which the logarithmic penalty
  punishes toward infinity the moment it is ever wrong. Almost *any* probabilistic
  model beats a 0/1 picker on log loss by construction. The honest takeaway is
  only that deterministic forecasts are fragile, not that this model has an edge.

### Evaluation discipline
- Predictions are **locked to a timestamped file** (`predictions_R16_LOCKED.json`)
  before kickoff and never revised in place.
- Scorelines are reported as **modal (most-likely) with their probability mass**
  (each is only ~10–12% likely), never as a single "predicted score" fact.
- Championship odds carry a **Monte Carlo standard error** (~0.13 pts at 100k
  runs), so the France-over-Argentina gap (~2.2 pts) is a real gap, not sim noise.

---

## Model vs the market (Opta)

Beating — or matching — a professional model or the closing betting line is the
real test of forecasting skill, and it is hard. Compared to the **Opta
supercomputer's** Round-of-16 probabilities (25,000 simulations):

| Team | Our model | Opta | Gap |
|------|-----------|------|-----|
| France | 20.1% | 28.9% | −8.8 |
| Argentina | 17.9% | 16.3% | +1.6 |
| Spain | 11.9% | 13.0% | −1.1 |

- **Argentina and Spain:** we land within ~1.5 points of Opta — independent
  convergence with a professional model is genuinely reassuring.
- **France:** we sit ~9 points lower. Opta rates France's path far higher after
  Germany's shock exit opened their side of the bracket. A real, stateable
  disagreement, not an error — our neutral-venue knockout model discounts the
  bracket-path advantage Opta prices in.

The full closing-line comparison (Pinnacle/bet365, de-vigged) is the ideal next
benchmark. See `market_compare.py`.

---

## Scenario analysis

- **Portugal's title case (5.4%)** is almost entirely gated on one match: they
  lose to Spain in the R16 in 59% of runs. Beat Spain and their odds jump to
  **13.2%**; reach the final and they win it **46%** of the time. Their route is
  to drag Spain to penalties (pens 7 vs 6).
- **"Portugal in the final without Argentina"** happens naturally in **~8%** of
  simulations (they are in opposite halves and only meet in the final). No
  rigging required — it is a real branch, most often ending Portugal vs Brazil.
- **Final matchups tested:** vs Mexico ("the Simpsons final") is a near coin-flip
  (Mexico 51%); vs Brazil, Portugal are clear underdogs (41%); vs Argentina,
  Argentina win 61% (better in regulation and on penalties).

---

## Repository

| File | Purpose |
|------|---------|
| `data/teams.csv` | The datasheet: ratings, managers, form, penalties, heat, diaspora, star-dependency, xG-sustainability, notes |
| `data/fixtures.csv` | Round of 16 fixtures with venue, host, altitude, heat and fatigue flags |
| `model.py` | Dixon-Coles engine + 7-feature scorecard + Monte Carlo. Run for R16 probabilities and championship odds |
| `bracket_walk.py` | Deterministic match-by-match path to a champion (favourite advances) |
| `pens_pipeline.py` | "Penalty rule" pipeline: tight games (>25% draw) decided by shootout ability |
| `draws.py` | Probability each R16 tie is level after 90 min (shootout risk) |
| `backtest.py` | Favourite hit-rate on the played Round of 32 |
| `evaluate.py` | Proper evaluation: RPS, Brier, log loss vs baselines, bootstrap CI |
| `market_compare.py` | Championship odds vs the Opta supercomputer benchmark |
| `lock_predictions.py` | Writes the timestamped, never-revised R16 forecast |
| `predictions_R16_LOCKED.json` | The locked pre-kickoff forecast |

### How to run

```bash
python3 model.py          # R16 probabilities + championship odds
python3 bracket_walk.py   # most-likely path to the trophy
python3 pens_pipeline.py  # penalty-rule champion (Argentina)
python3 evaluate.py       # RPS / Brier / log loss vs baselines
python3 market_compare.py # championship odds vs the Opta supercomputer
python3 lock_predictions.py   # regenerate the timestamped lock file
```

Requires Python 3 and numpy. Every rating is an editable prior in
`data/teams.csv` — change a number, re-run, watch the forecast move.

---

## Data sources

- Round of 16 bracket and Round of 32 results: live web sources (Al Jazeera,
  Sky Sports, FOX Sports, ESPN, Wikipedia knockout-stage bracket).
- Squads, managers and formations: FIFA, ESPN, MyLineups, team announcements.
- Ratings are informed pre-tournament priors, blended with verified tournament
  form. They are explicit and editable, not black-box outputs.

---

## Honest limitations

- Small validation sample (15 knockout ties, one round).
- Several inputs (heat tolerance, star-dependency, manager scores) are
  subjective priors, stated openly rather than hidden.
- Host-nation home advantage is assumed for R32 backtest venues.
- No model predicts a penalty shootout; those are treated as ~coin-flips shaded
  by penalty ability.
- The scorecard uses hand-set subjective weights, not learned ones, and risks
  double-counting signal the Dixon-Coles ratings already capture (see caveat above).
- An Opta benchmark is included, but the full de-vigged closing-line comparison
  (Pinnacle/bet365) — the true test of edge — is still future work.
- The "two-champion story" is two different methods (probabilistic vs a penalty
  decision rule), not one model with two answers. Stated as such.
- The 52–48 final is, statistically, a coin-flip; the split is well within noise.

---

## LinkedIn assets

- A 7-slide carousel (hook → method → criteria → R16 calls → championship odds →
  honest evaluation → Portugal close).
- A single bracket poster: Round of 16 to champion, France's road in gold,
  penalty coin-flips flagged, dark-horse/coin-flip/Ronaldo callouts.

Positioning: lead with method, not the pick; probabilistic framing; put the
honest evaluation up front; end with a question.

---

*Built by Ronit Jitesh. Dixon-Coles + Monte Carlo. Predictions locked before kickoff.*
