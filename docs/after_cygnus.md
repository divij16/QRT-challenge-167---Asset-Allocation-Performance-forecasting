# What changed after Cygnus?

[Back to the project](../README.md) · [Earlier experiments](experiments.md) · [Later public results](../reports/after_cygnus.csv)

Cygnus reached 90.37% by estimating portfolios and combining those estimates with later reports. That left an identification problem. Several portfolios can fit a short history almost equally well. They can disagree on the one day that matters.

## Which companies belonged in a portfolio?

Suppose two stocks had similar returns on Monday. Most of the trading activity on Tuesday was in the second stock. On Wednesday one rose and the other fell. Signed trading amounts from Tuesday can help choose the more plausible holding before using Wednesday’s realized prices.

The experiments from Carina through Norma changed how much history to trust, which companies could enter, and how to combine estimates that use the same data. One useful check was to ask whether an extra estimate still explained errors **after** accounting for the existing model. Ten slightly different versions of the same idea can otherwise outvote a better independent clue.

Eridanus explored trading activity relative to shares outstanding. Dorado checked when price histories first supported a return calculation. Antlia learned how to combine related estimates with a penalty that discourages extreme weights. Hydrus then slipped from 91.40% to 91.39%. I kept that result in the record. A small difference after many trials is weak evidence for a new effect.

## Why did two reports disagree about one day?

Imagine a rule that buys the stocks with the highest recent return. A three-day window containing returns of +2%, −1% and +1% sums to +2%. Move the same window forward and replace +2% with −2%. The sum becomes −2%. A portfolio using that rule may now sell the stock. Its recorded exposure to the same realized move can change.

Rigel compared adjacent versions of the price history. The same network estimated weights for each version. I checked whether the resulting difference in portfolio returns resembled the difference seen in later reports. Earlier linear estimates helped reduce the influence of noisy network outputs. Only four weekly strategies received this particular adjustment. Rigel also bundled other price and membership changes, so the score difference cannot be attributed to the network alone.

## What if the required input is missing?

A new listing can have stock prices before it has a full set of accounts. If the portfolio uses reported earnings, treating an unavailable number as a measured zero can put the company in the wrong group. Lepus considered several possible starting weeks and gave more weight to the ones that best reproduced visible returns and trading amounts.

I also tested whether several portfolios shared a group of stocks with unusually low weights. This correction was restricted to cases without a later reading. Changes to estimated membership, concentrated positions and daily market adjustments were included in the same entry.

## What did 93 changed decisions buy?

The number of test predictions that changed is observable. The hidden answers for those rows are unavailable. The table instead uses separate, labeled exercises in which we can count both sides of the trade.

| Rigel to Lepus | Examples | Changed | Fixed | Lost | Net |
|---|---:|---:|---:|---:|---:|
| Development, masked | 17,650 | 115 | 63 | 52 | +11 |
| Recent, masked | 32,570 | 148 | 91 | 57 | +34 |
| Older, labeled | 11,606 | 29 | 12 | 17 | −5 |

Each binary switch either repairs a mistake or creates one. For the recent check, the number fixed is (148 + 34) / 2 = 91. The other 57 changes hurt. The [underlying counts](../reports/rigel_to_lepus.csv) are checked by [unit tests](../test_information.py).

The public score rose from 0.9195 to 0.9197, a change of **0.02 percentage points** at the reported precision. No individual test label can be read from this. The checks use different dates and information, and many observations share a market day. These counts are correlated and were consulted repeatedly during development. I would reserve new dates before making a claim about performance on future data.

## The interview takeaway

The most useful question was “When did I first know this number?” A later report is informative precisely because the outcome has happened. A forecasting experiment has to remove it, keep all portfolios from one date together, and evaluate later dates with a gap after training. A reconstruction experiment can use it if the purpose and timing are made explicit.
