# Cygnus · How I reached 90.37% on QRT Challenge 167

Imagine you have a portfolio's last 20 returns. Can you tell whether its next return will be positive? Now imagine a second report arrives a few weeks later. Its history might include the very day you were trying to predict.

That observation changed my approach to [QRT's Asset Allocation Performance Forecasting challenge](https://challengedata.ens.fr/participants/challenges/167). I started by asking what past returns could tell me about the future. Then I asked what the available reports and realized stock prices could tell me about an event that had already happened.

| Approach | Information used | Reported public accuracy |
|---|---|---:|
| ForecastTransitions | One market snapshot at prediction time | **51.31%** |
| CrossFlow | Historical reconstruction, early reference | **83.83%** |
| Sirius | Reconstruction with portfolio-specific stock preferences | **89.56%** |
| Cygnus | Reconstruction with revised market factors and refitted holdings | **90.37%** |

**The distinction matters.** Cygnus uses information that arrives after the prediction date. Its score measures retrospective reconstruction. ForecastTransitions is the separate experiment to read for forward prediction. The table groups results by method. I ran the strongest forecast comparison separately as the reconstruction work progressed.

[Walk through the notebook](Cygnus.ipynb) · [Read the method](docs/method.md) · [See every experiment](docs/experiments.md) · [Check the evidence](docs/evidence.md)

![Reported public accuracy rose from 83.83 percent with CrossFlow to 90.37 percent with Cygnus. Some attempts lost ground.](assets/progress.png)

## Three discoveries that changed the model

### 1. A later report could contain a second reading

The challenge gives each allocation a rolling history of performance and signed volume, plus a turnover measure. The dates are anonymized. Comparing shifted histories helped check which reports could be neighbors.

![A Wednesday report leaves Thursday unknown. A Friday report contains a new reading for Thursday.](assets/overlap.png)

On historical examples, a later reading at lag 2 agreed with the target sign **91.95%** of the time. At lag 20 that fell to **83.97%**. The reading can change as the allocation and risk estimates change. I treated it as a clue with a measurable error.

This only covered **18,430 of 31,870** rows under the estimated alignment. That left **13,440** rows without a second reading. The historical agreement rates are diagnostics on matching pairs. I have no separate leaderboard score for using only this overlap.

### 2. Two portfolios can have the same past and opposite next returns

Consider two possible portfolios. Both made 1% yesterday. Given the same realized stock moves today, portfolio A makes 0.10% while portfolio B loses 0.30%. An estimate based only on yesterday's return cannot tell which portfolio was held.

Signed trading volume gives a second measurement. It can help distinguish the holdings. In the [three-stock example](docs/method.md#two-portfolios-one-observed-return), the two portfolios imply signed values of −90 and −130. Observing −90 points to A. With many stocks and noisy histories, I estimated a range of plausible exposures and allowed them to change over time.

### 3. Better stock returns meant the holdings model needed a refit

Some apparent changes in the portfolio came from how I removed common market moves. **Lyra** separated the discovery of those moves from the estimate of how strongly each stock responded. **Cygnus** then re-estimated how long positions persisted, how returns related to volume, and which stocks were likely eligible.

From Sirius to Cygnus, **892 test decisions changed**. In a separate historical check with known outcomes, 240 changes helped and 148 hurt, for **92 net additional correct signs**. Those historical counts say nothing about which individual leaderboard decisions were right.

## Where the learning happened

I used AI assistance for code and analysis. I chose the hypotheses, checks and submissions. After Aurora, a local model automated parts of the search. One early result, Kepler, actually scored lower. Later, Orion learned which of 148 proposed corrections to trust, depending on the portfolio and the available evidence.

Holding the subsequent inputs fixed and removing Orion cost 63 correct decisions in a recent masked exercise and 23 in the historical check. That comparison measures the effect inside this pipeline. The leaderboard gives only one score per submission.

## Run the examples

Use Python 3.10 or later from the repository root. The examples need NumPy and work offline once it is installed.

```bash
python -m pip install -r requirements.txt
python cygnus_demo.py
python -m unittest -v
```

[Cygnus.ipynb](Cygnus.ipynb) includes the outputs. Open it in Jupyter to change the invented weights, test a different second reading, or fit a small model that learns when to use each estimate. The [reports](reports) folder holds aggregate counts and the participant-reported scores at their recorded precision.

## Scope and credit

This is a data-free explanation of the path to Cygnus. The examples reproduce the calculations on invented inputs. Producing the original entry requires private research inputs and market histories that are excluded here. There are no challenge rows, submission files, security-level histories, trained weights or credentials.

The work builds on public investigations by [MaxCoppa](https://github.com/MaxCoppa/qrt-asset-allocation-performance-forecasting-2026-leakage) and [Zihang Yin](https://github.com/jason003355/qrt-2026-asset-allocation), and on earlier SelectTrust and CrossFlow work. See [sources and limitations](docs/evidence.md#sources-and-credits) for market data credits. Check the applicable competition rules and data licences before using external prices or later reports. The reported results do not establish private leaderboard performance or a trading strategy.
