# LinkedIn post — World Cup 2026 model

Single Document (PDF carousel) post. Paste the caption in the body, put the link
in the first comment (never the post body — a body link cuts reach).

---

## Caption (post body)

I built a 100,000-simulation model for the 2026 World Cup knockouts, locked before a ball was kicked. Then I did the part most prediction posts skip: I tested whether it actually beats just picking the favourite.

It doesn't. And that's the most useful thing in it.

The model is a Dixon-Coles goals model feeding a Monte Carlo simulation of the whole bracket. It rates every team on strength, form, the manager, altitude, heat, penalty ability, and the fact that the whole tournament is in the Americas, so the Latin giants barely play an away game.

It picks France (20%), then Argentina (18%), Brazil (14%), Spain (12%), with Mexico the dark horse at 8%. Those track the Opta supercomputer closely on Argentina and Spain.

Backtested on 15 knockout ties already played, using only pre-tournament ratings, it scored 0.177 on the ranked probability score. Backing the favourite scored 0.133. It lost, and the confidence interval crosses zero. On 15 games with almost no upsets, nothing beats the favourite, and no model can prove skill on a sample that small. A forecast is only worth something if you say that out loud.

My heart says Portugal. My model says France. The numbers say wait and see.

Who's the dark horse the model is underrating?

Method and code in the comments.

#SportsAnalytics #WorldCup2026 #Forecasting

---

## First comment (put the link here, not in the body)

Full method, the honest evaluation, and the reproducible code here: [your GitHub / write-up link]

The predictions were locked and timestamped before kickoff (predictions_R16_LOCKED.json), so nothing here is written with hindsight.

---

## The carousel (8 slides, export to one PDF)

1. Hero — gold trophy, "Who lifts the trophy?", France 20%
2. Championship odds — bar chart, four-way race + Mexico dark horse
3. Road to the trophy — full bracket, France's path in gold, penalty flags
4. Round of 16 — who advances, five coin-flip ties flagged for penalties
5. What the model knows — altitude, heat, penalties, home crowds
6. The honest test — RPS 0.177 vs favourite 0.133, it did not beat the naive rule
7. Model vs the market — our odds vs the Opta supercomputer
8. Takeaway — heart says Portugal, model says France, plus the question

---

## Posting checklist

- Format: LinkedIn Document (PDF) post, slides at 4:5 portrait.
- Link in the first comment only. No link preview card in the body.
- Post Tue-Thu, roughly 7-9am UK time.
- Reply to every substantive comment in the first 60-90 minutes (the golden hour).
- Keep it to this one post. No series.

---

*Ronit Jitesh · Dixon-Coles + Monte Carlo · predictions locked before kickoff.*
