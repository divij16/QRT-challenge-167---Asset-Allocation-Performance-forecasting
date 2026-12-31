# How I reconstructed a portfolio return

[Overview](../README.md) · [Experiment diary](experiments.md) · [Evidence](evidence.md)

## What a prediction means

An allocation is a set of positions in stocks. A positive weight represents a long position and a negative one a short position. Let $w_t$ be today's weights and $r_{t+1}$ the vector of stock returns over the next session. The portfolio earns

$$
y_{t+1} = w_t^\top r_{t+1}.
$$

The challenge asks whether that number is strictly positive. A predicted margin of zero maps to class 0. A margin is a signed estimate and has no direct probability interpretation.

A forecaster at time $t$ must work without the realized $r_{t+1}$. In the retrospective experiment I had historical prices for that day. I still had to work out the calendar, the stocks, the relevant adjustment to each return and the portfolio weights. Each is a source of error.

## 1. Establish what can be forecast

I compared always calling positive, following the last sign and models that use more of the 20-session history. Returns measure direction, signed volume captures which side of the portfolio saw more trading activity, and turnover helps distinguish rapid trading from persistence.

The stronger forecast used one market at one timestamp. It compared portfolios within that snapshot and asked whether the way returns and volumes moved from one day to the next had repeated in the recent history. The forecasts combined regularized linear models, boosted trees and temporal networks across experiments. The Transitions model added features measuring how changes in the panel carried forward. A separate explanation for each row decomposed its forecast into positive and negative contributions.

I grouped rows by inferred date, put a 45-calendar-day gap between fitting and evaluation, and kept later reports and realized prices out of the scoring inputs. I checked that inserting unrelated dates and changing row order did not change the signs in the tested examples. ForecastTransitions got 29,848 of 56,180 historical signs right. The reported public result was 51.31%. The historical comparison was reused, so small differences between versions are uncertain.

## 2. Look for evidence inside the supplied histories

The numeric date IDs were shuffled. Sorting them would give a misleading time axis. I used the earlier calendar alignment from the SelectTrust and CrossFlow work and tested it by shifting histories by one session. If two reports are neighbors, many signed-volume entries can line up exactly. As a control, I deliberately compared reports 43 positions apart.

For example, the average exact overlap in the group mapped to South Korea was 39.03% for the neighboring comparison and 0.066% for the displaced comparison. A zero match rate on an individual pair does not rule out overlap. A new normalization or stock list can change an entire history.

![An unknown Thursday appears in Friday's historical window.](../assets/overlap.png)

I then used historical training labels to check how often a reading from a later report had the right sign. The lag-2 reading agreed on 234,227 of 254,722 comparisons. By lag 20 it agreed on 202,760 of 241,456. These observations share dates, and the same target can contribute to multiple lags. They cannot be pooled into one independent accuracy estimate.

| Test coverage under the estimated alignment | Later reading available | No later reading | Total |
|---|---:|---:|---:|
| Weekly family | 16,840 | 12,276 | 29,116 |
| Daily family | 1,590 | 1,164 | 2,754 |
| Total | 18,430 | 13,440 | 31,870 |

This is the first change of task. The later snapshot already puts the method on the retrospective side, even before adding external prices. It also leaves more than two out of five rows without a second reading.

## 3. Connect the stock market to the portfolios

I aligned exchange sessions, adjusted stock prices, trading values and company information to four inferred markets. A missing holiday shifts every subsequent day. A mistaken adjustment for a split changes both a return and the following day's reversal position. That is why data checks sometimes helped more than adding another learner.

Five daily portfolios acted as measuring instruments. They were well approximated by one- and five-session reversals and momentum over 20, 120 and 250 sessions. The longest signal skipped the most recent ten sessions. I centered each signal across eligible stocks and divided by the sum of absolute weights. A sixth portfolio appeared to combine the five. These are inferred rules, and different stock lists can still fit similar histories.

### Two portfolios, one observed return

Here is the example implemented by `portfolio_example()`. A basis point (bp) is 0.01 percentage points. All values are invented.

| Quantity | Stock A | Stock B | Stock C |
|---|---:|---:|---:|
| Portfolio 1 weights | +0.50 | −0.30 | −0.20 |
| Portfolio 2 weights | +0.50 | −0.10 | −0.40 |
| Yesterday's return in bp | +100 | −100 | −100 |
| Yesterday's trading value | 100 | 200 | 400 |
| Today's realized return in bp | 0 | −100 | +100 |

Both portfolios earned 100 bp yesterday. But for portfolio 1 the signed trading value is $0.5(100)-0.3(200)-0.2(400)=-90$. For portfolio 2 it is −130. If the observed value is −90, the first portfolio fits. Applying today's realized moves gives **+10 bp** for the first portfolio and **−30 bp** for the second.

In this toy example I hold the weights fixed. Three exact constraints determine three weights. Real observations involve many more stocks, moving positions, noise and a signed-volume series normalized by a rolling scale. A weighted sum of traded values divided by a rolling median of its absolute magnitude served as an approximation. A single raw sum cannot be directly substituted for that series.

### Infer weights when the system has many solutions

I used a Gaussian process, a model for how related two unknown positions should be across dates. Its covariance encodes a simple prior. A stock held on two nearby dates should usually have similar weights, especially for a low-turnover portfolio. A new week, high turnover or a change in eligibility can weaken that relationship.

For linear measurements $z=Hw+\epsilon$ with prior covariance $K$ for positions and error covariance $R$, the zero-mean Gaussian conditional estimate is

$$
\hat w=KH^\top(HKH^\top+R)^{-1}z.
$$

Rows of $H$ can describe stock returns or trading activity. The formula explains why adding another kind of observation can help. The practical calculation used linear solves and approximations for the scaling, stock membership and time variation. It estimated plausible holdings without claiming unique identification.

## 4. Use the surprise in a later reading

Suppose the original portfolio estimate is +10 bp. The model expects the later revision of the same day to be +26 bp. The later report actually says +6 bp. It is positive, but it is **20 bp weaker** than expected. If previous evidence supports a gain of 0.65, the updated estimate becomes $10+0.65(6-26)=-3$ bp.

$$
\hat y = \mu_0 + \beta(a-\mu_1),\qquad
\beta = \frac{\operatorname{Cov}(y_0,y_1\mid X)}{\operatorname{Var}(y_1\mid X)}.
$$

Here $a$ is the later observation, $\mu_0$ and $\mu_1$ estimate the original and revised returns, and $X$ is the other visible evidence. The gain is limited for stability. A missing reading leaves $\mu_0$ unchanged. The example shows why mechanically copying a positive sign can be a mistake.

## 5. Learn when a correction deserves weight

Different reconstructions disagree. The useful question is whether a particular disagreement is informative for this portfolio. For example, a correction inferred from peers may help a single report more than a report that already has a direct second measurement.

A local search system introduced after Aurora fitted candidate corrections and compared them on separate dates. Later, Orion used 148 possible signed adjustments, 62 context measurements and three flags for a pair, a fast strategy and the combination. It learned a change to a reference margin. A robust loss on return errors reduced sensitivity to extreme days. A sign loss gave additional weight to getting the side of zero right.

Seven model specifications, three seeds and five saved epochs per run gave 105 checkpoints from 21 training runs. The training set had 163,020 examples. Related checkpoints share information. The final correction was scaled by 0.84 on single rows and 0.54 on pairs, then by another 0.74 for fast strategies. These were development choices. The smaller example in [the notebook](../Cygnus.ipynb) uses ridge regression and one interaction so the learned rule is easy to inspect.

## 6. Estimate market moves and each stock's response separately

In Lyra I looked again at a problem that affected every inferred portfolio. When a whole market rises, part of an individual return may have little to do with that stock. I wanted to estimate what was left after removing the common movement.

I smoothed about five years of stock histories with a five-session half-life. I used the leading directions of the smoothed covariance to define factors and estimated daily responses using the original daily returns. With centered, membership-weighted daily returns $D$, directions $U$ and daily factor scores $F=DU$, I estimated

$$
B=\operatorname{argmin}_B\|D-FB\|_F^2,\qquad D_{\rm residual}=D-FB.
$$

The direction that best identifies a shared move in smoothed data need not be the right daily response for each stock. Separating those jobs was the key change. The larger implementation softened the cutoff near 15 factors, blended a small amount of smoothed covariance into the regression and undid the stock weighting. The demo uses a fixed rank to show the idea.

## 7. Refit the rest of the system

Lyra changed what a stock return meant. Keeping all the earlier holding and volume assumptions fixed would leave them compensating for errors that had changed. Cygnus re-estimated those relationships.

For positive covariance scales, I combined a prior, a leave-one-out estimate and a joint likelihood estimate with weights 0.05, 0.46 and 0.49 on their logarithms. I revisited the timing of holdings, then updated the likely stock list using the five simple portfolios, trading activity and turnover. Membership fitting used three rounds with three sampling chains and 12 iterations per round.

The weekly update to the Lyra margin was

$$
\Delta = 0.80\left(0.12 D + 0.33 C + 0.55 T + 0.67 U\right).
$$

| Term | What changed |
|---|---|
| $D$ | Updated stock inputs |
| $C$ | Updated inputs and recalibrated covariance |
| $T$ | Those changes plus the timing of positions |
| $U$ | Separate change from revising eligible stocks |

The first three terms are alternatives measured from the **same starting point**. Their weights sum to one. Adding all three at full strength would count shared evidence repeatedly. The outer factor limits the size of the correction. Daily rows took 62% of the membership change. These choices were made after examining development comparisons.

[Continue to the experimental record](experiments.md) or [inspect the checks and caveats](evidence.md).
