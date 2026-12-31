# Can a later portfolio report reveal yesterday’s return?

A case study in time-series validation, portfolio reconstruction and look-ahead bias for [QRT Challenge 167](https://challengedata.ens.fr/challenges/167).

The task asks whether the next portfolio return will be positive. My forward model scored **51.31%** on the public leaderboard. When I allowed later reports and realized stock moves, I could often work backwards to the sign of a return that had already happened. The best reconstruction I recorded in this study scored **91.97%**.

| Question | Information available | Public accuracy |
|---|---|---:|
| What could a forecaster know? | Organizer’s LightGBM benchmark | 50.79% |
| What could my model infer at the time? | ForecastTransitions, one market snapshot and its history | 51.31% |
| What could I recover after the fact? | Cygnus, overlapping reports and refitted exposures | 90.37% |
| How much did timing and membership matter? | Rigel, revised rolling windows and other changes | 91.95% |
| What if newly listed companies lack accounts? | Lepus, revised coverage, weights and membership | 91.97% |

The organizer reports its [benchmark](https://challengedata.ens.fr/challenges/167). The other scores are my public results, rounded for display. I recorded **3rd of 2,142** at the Rigel checkpoint. That observation belongs to Rigel. I do not have a corresponding rank for Lepus or a final private result.

## Run a controlled experiment in under a minute

Use Python 3.10 or newer and NumPy. The experiment needs no API keys, external data or network access after installation.

```sh
python -m pip install -r requirements.txt
python information_test.py
python -m unittest -v
```

[The simulation](information_test.py) generates anonymous portfolios with 20 days of past returns and signed trading amounts. The last stock move is random and independent of that history. Try changing the seed with `python information_test.py --seed 193`.

1. **Forecast.** Before the move, repeat the most recent sign. The simulator gives this rule no genuine predictive edge.
2. **Reconstruct.** Estimate which stocks the portfolio held from past measurements. Once the last stock moves are known, multiply them by those weights. Include signed trading amounts as a second way to identify the holdings.
3. **Test the explanation.** Shuffle the realized moves across portfolios and disable the second report. If accuracy falls back toward chance, the timing of the inputs explains why the earlier result was so high.

The optional second reading sometimes hurts. With seed 193 it reduced the number correct from 1,087 to 1,083 on 1,200 simulated portfolios. It is a noisy measure of the same day.

![A later Friday report can include Thursday, which was missing from Wednesday’s report.](assets/overlap.png)

## What the real data suggested

- Of 31,870 test rows, **18,430** had a possible second reading under my alignment. That left **13,440** needing a different approach.
- Two candidate portfolios can have the same return yesterday and opposite signs today. The [three-stock example](docs/method.md#two-portfolios-one-observed-return) shows how signed trading activity can distinguish them.
- The final change from Rigel to Lepus flipped **93** test decisions. On older labeled data it lost five net correct decisions. On recent masked data it gained 34. The [audit](docs/after_cygnus.md) explains how both can be true.

## Explore the project

| Start here | What you can check |
|---|---|
| [Cygnus notebook](Cygnus.ipynb) · [Python examples](cygnus_demo.py) | See the arithmetic of overlapping returns, market factors and regularized corrections. |
| [Path to 90.37%](CYGNUS.md) · [Method](docs/method.md) | Follow the move from prediction to reconstruction. |
| [After Cygnus](docs/after_cygnus.md) | See why rolling windows, missing company accounts and small regressions mattered. |
| [Evidence and sources](docs/evidence.md) · [Aggregate reports](reports/) | Recalculate the scores, review assumptions and check attribution. |

## Limits and credit

These are runnable teaching examples and aggregate results. They exclude competition rows, real holdings, individual predictions, licensed histories, fitted arrays and credentials. They cannot recreate a competition entry. The simulation assumes fixed weights within one report and uses simplified trading amounts. Actual allocations can change.

I wrote or adapted parts of the models and used AI assistance for experimentation, analysis and documentation. This work builds on [MaxCoppa’s overlap investigation](https://github.com/MaxCoppa/qrt-asset-allocation-performance-forecasting-2026-leakage), [Zihang Yin’s QRT work](https://github.com/jason003355/qrt-2026-asset-allocation), SelectTrust and CrossFlow. Repeated use of validation and public scores creates selection bias. None of these results establishes a live trading strategy.
