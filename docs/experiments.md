# The route to Cygnus

[Overview](../README.md) · [Method](method.md) · [Evidence](evidence.md) · [Scores at recorded precision](../reports/scores.csv)

The percentages below are participant-reported public results, rounded for reading. A dash means I have no reported score for that step. Each test changed a bundle of decisions. A score difference cannot identify the effect of any one line of code.

## Start with the question a real forecaster faces

With only one snapshot, I tried the previous sign, a model for each portfolio's recent history, and models that compared allocations with one another. ForecastTransitions looked for repeated changes in the relationships between them. The best of these comparisons reached 53.13% in a reused historical year and **51.31% on the public leaderboard**. I include this later benchmark here to make the difference between the two tasks clear.

The bigger discovery was that the anonymized histories overlapped. A later report could give a reading for a day hidden in an earlier report. It sometimes disagreed, and many rows lacked a match. The [overlap check](evidence.md#did-another-report-help) was a study using the supplied histories. There is no isolated leaderboard score for it.

I continued from existing SelectTrust and SelectVote work. One older filename suggested about 83.8%. CrossFlow is the first result in this record with a precise reported number. It already incorporated external information.

## From overlap to estimated holdings

| Experiment | Why I tried it and what I learned | Public |
|---|---|---:|
| CrossFlow | Earlier votes were highly correlated. I tested whether signed trading activity added evidence for slow portfolios without a second observation. Only 43 test signs changed. | 83.8343% |
| TurnBlend | A small filter left most single reports untouched. I mixed stock-level, pooled and linear estimates according to turnover. This changed 664 decisions. | 84.16% |
| Pulse | Five daily allocations behaved like simple reversal and momentum rules. Rebuilding their positions provided an independent estimate, but the daily family was small. | 84.31% |
| Orbit | A missing stock forces the fit to explain its return with other holdings. I expanded the price and trading panels, checked calendars and added portfolios built from stock characteristics. | 84.989% |
| Prism | A portfolio could match returns while contradicting trading activity. I fitted returns and signed volumes together, allowed the scale to vary and corrected calendar joins. This was the biggest jump between consecutive reported results. | 86.01% |
| Vector | I used the five daily rules as checks on whether a stock belonged in the eligible pool. A proposed entry or exit had to be plausible and explain multiple observations. | 86.70% |

## When holdings change

| Experiment | Why I tried it and what I learned | Public |
|---|---|---:|
| Drift | A single persistence horizon could misread a position that changed rapidly or stopped trading. I let exposure persistence vary, reduced uncertain positions and accounted for suspensions. | 86.94% |
| Axis | I used turnover and the consistency of price and volume to distinguish slow from fast changes. I reduced the adjustment on pairs because they already had another reading. | 87.24% |
| Delta | I varied the covariance assumptions and learned how much to trust the differences. The evidence was strongest for unpaired weekly rows, so I left the other signs alone. | 87.40% |
| Halo | I refined common market moves, style and trend estimates. The later masks gained 106 signs while the historical archive lost five. I kept both checks visible. | 87.455% |
| Cedar | Company reports and changes in holdings added 17 historical and 131 masked hits. The public score slipped slightly. A local win could fail to carry over. | 87.449% |
| Summit | I restarted from Halo, used 41% of Cedar's change on single portfolios and revised shared market risk. A separate stock response estimate targeted some faster strategies. | 87.80% |
| Beacon | The sixth daily allocation looked like a mix of the first five. Normalizing its combined stock weights provided another test of which stocks were present. | — |
| Harbor | I tried multiple reporting delays and financial ratios. Near the start of the later data I also borrowed earlier histories, giving them less weight over time. | 88.10% |
| Aurora | Very recent listings in Japan appeared too often. I lowered their initial eligibility, modelled reporting events and corrected a session join for Japanese price features. | 88.20% |

## What automation did and where it failed

The early experiments were researcher-directed with AI assistance. After Aurora I built a local process to fit candidate corrections, search their settings and compare them on separate dates. I still chose what information a model could see and whether to submit an entry. The search had no automatic access to the public score.

| Experiment | Why I tried it and what I learned | Public |
|---|---|---:|
| Kepler | A model searched 16 settings and could combine up to seven candidates. It improved an approximate historical reference and weakened on the saved Aurora comparisons. The public loss made me prefer comparisons against the exact same parent. | 88.12% |
| Solstice | I went back to Aurora. Some large Japanese moves had been treated as splits. I checked them against trading ranges and price limits, restored plausible moves and refitted risk. | 88.45% |
| Meridian | I revisited how trade values were recorded and trained a network for eight fast strategies in each market. A comparable stock-list refit reduced the apparent benefit. The public result fell. | 88.42% |
| Equinox | I restarted from Solstice. I separated changes in the eligible stock list from the week in which a position was actually held. I also allowed volume errors to persist across related observations. | 88.55% |
| Vega | The Gaussian model could shrink a genuinely large position too far. A mixture model distinguished a strong holding from a noisy estimate and considered whether it stayed in place. | 88.76% |
| Zenith | Several timing corrections reacted to the same evidence. I compared 30 covariance choices and let new estimates displace older ones. Simply adding the new timing adjustment had hurt the fast group. | 88.9928% |

## When to replace a previous estimate

| Experiment | Why I tried it and what I learned | Public |
|---|---|---:|
| Polaris | A fixed 40% move toward a rebuilt estimate lost 19 recent masked signs. I combined a correction to Zenith with a fresh estimate, using different amounts for fast portfolios, slow portfolios and paired observations. | 89.49% |
| Sirius | Portfolios with similar turnover can favor different stocks. I varied the position model by size, age, liquidity, volatility and availability of reports. Daily rows kept their previous decisions. | 89.557% |
| Altair | A wider second-stage fit gained 30 recent simulated signs but lost five on actual historical next-day examples. Its public score also fell. I returned to Sirius. | 89.44% |
| Deneb | I focused on fast portfolios, comparing immediate, weekly, lagged and smoothed responses. The new proposal shared information with the old one, so I subtracted part of the old correction. Only 69 test signs changed. | — |
| Orion | Different corrections worked under different conditions. A neural ensemble learned how much to trust them given the market, turnover, uncertainty, disagreement and the presence of a later report. | — |
| Lyra | I separated the factors extracted from smoothed returns from the response of each stock on a daily basis. This changed the residual returns used to reconstruct the portfolios. | — |
| Cygnus | I refitted the volume and return covariance, the persistence of holdings and the stock list under those revised returns. I kept the changes partial because the estimates shared errors. | **90.37%** |

The public difference from Sirius was **0.813 percentage points**. It spans Deneb, Orion, Lyra and Cygnus together. I cannot attach separate public improvements to the three intermediate models. The [historical and masked checks](evidence.md#what-changed-after-sirius) show where the local gains appeared.

## What I would keep from this investigation

1. Define the information available at the decision time before measuring accuracy.
2. Test an inferred calendar, stock list or data adjustment against something observable.
3. Compare two models on the same rows. Count the errors introduced as carefully as the errors corrected.
4. Keep the failed variants in the record. Otherwise the final score hides how often a promising change failed.
