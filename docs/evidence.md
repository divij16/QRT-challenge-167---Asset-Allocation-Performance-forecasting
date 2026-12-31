# What the scores can tell us

[Overview](../README.md) · [Method](method.md) · [Diary](experiments.md)

## Three kinds of result

- **Public scores** were reported by the participant after submitting files. [The score log](../reports/scores.csv) keeps the supplied precision. A blank means unreported. The scores were consulted during development and may overstate performance on a new sample.
- **Historical checks** use training data with known outcomes. I could see which rows were corrected or broken, and compare two estimates on the same rows.
- **Masked checks** hide a value that was originally visible inside a history. They let me test newer market conditions. The model sees a different information set from the one available for a true next-day target.

All values printed from synthetic examples are illustrations. They carry no information about the hidden labels.

## What could be forecast at the time?

The [forecast comparison](../reports/forecast_2015.csv) used the same 56,180 observations on 216 inferred dates from January through October 2015. I kept a gap between fitting and evaluation. The reported public score for ForecastTransitions was 0.5131471603388766.

| Predictor | Correct | Accuracy |
|---|---:|---:|
| Always positive | 28,275 | 50.33% |
| Most recent sign | 29,206 | 51.99% |
| Snapshot | 29,532 | 52.57% |
| Local | 29,771 | 52.99% |
| Panel | 29,734 | 52.93% |
| ForecastTransitions | 29,848 | 53.13% |

The last model added 642 correct decisions over the previous sign. Resampling five-date blocks gave a descriptive 95% interval from 52.17% to 54.08% for its accuracy. The interval for its advantage over Local included zero. I consulted this year more than once, so the interval does not account for the search across models.

## Did another report help?

I matched historical targets from 2012 through November 2015 to the same session in a later report. Each row below is a separate comparison. The [aggregate counts](../reports/overlap.csv) are sufficient to recompute these percentages.

| Lag in sessions | Comparisons | Matching signs | Agreement |
|---:|---:|---:|---:|
| 1 | 255,274 | 228,544 | 89.53% |
| 2 | 254,722 | 234,227 | 91.95% |
| 5 | 253,066 | 226,952 | 89.68% |
| 10 | 250,306 | 217,899 | 87.05% |
| 15 | 248,926 | 212,430 | 85.34% |
| 20 | 241,456 | 202,760 | 83.97% |

The first reading performed slightly worse than the second. A preliminary calculation is one possible explanation. The data establish the pattern but do not reveal the reporting mechanism. It would be misleading to describe 91.95% as an achievable score for all test rows.

## What changed after Sirius?

The [aggregate validation table](../reports/validation.csv) uses two different exercises. The archive holds 11,606 next-day examples on 59 historical dates across Hong Kong, South Korea and mainland China. It includes paired and unpaired observations. The recent comparison holds 32,570 weekly observations across 223 dates in all four markets, with lags 2, 8 and 15 masked. It has no pairs. Both checks were consulted during the research.

| Model | Historical hits | Gain vs Sirius | Recent masked hits | Gain vs Sirius |
|---|---:|---:|---:|---:|
| Sirius | 9,804 | — | 28,695 | — |
| Deneb | 9,812 | +8 | 28,702 | +7 |
| Orion | 9,829 | +25 | 28,748 | +53 |
| Lyra | 9,850 | +46 | 28,819 | +124 |
| Cygnus | **9,896** | **+92** | **28,902** | **+207** |
| Cygnus with Orion's correction removed | 9,873 | +69 | 28,839 | +144 |

**Why count both gains and losses?** If a model fixes 240 signs while breaking 148, the real gain is 92. The historical comparison went from 84.47% to 85.27%. In the more recent masks, 659 fixes and 452 regressions moved accuracy from 88.10% to 88.74%. The comparisons against Sirius involved 388 and 1,111 changed signs respectively.

When a later input was unavailable I kept the parent estimate. This left 1,152 historical and 128 recent rows in the denominators. The new fit had inputs for all test rows.

A comparison grouped by date gave approximate standard errors of 21.7 and 37.2 hits for the gains of 92 and 207. Allocations on one day share market shocks, so treating every row as independent would be misleading. Grouping by date still leaves selection effects and dependence between nearby dates.

**Where the neural term mattered.** Removing Orion at fixed later inputs cost 23 historical and 63 recent hits. It changed 341 final test decisions. Refitting the whole pipeline without Orion could give a different answer. This exercise cannot identify Orion's standalone public score.

## What can be reproduced here?

The notebook recomputes the tables from aggregate counts and runs every numerical illustration with invented inputs. The private research run also regenerated 105 model checkpoints from prepared training matrices and reproduced the submitted Cygnus file byte for byte on the original CPU environment. That check covered the final fitting and scoring path. It did not rebuild every upstream market history from scratch. These matrices and the submission are excluded from this repository.

## Sources and credits

- [QRT challenge description](https://challengedata.ens.fr/participants/challenges/167) and [Challenge Data FAQ](https://challengedata.ens.fr/FAQ) for the task and evaluation context.
- [MaxCoppa's leakage investigation](https://github.com/MaxCoppa/qrt-asset-allocation-performance-forecasting-2026-leakage) and [Zihang Yin's reconstruction discussion](https://github.com/jason003355/qrt-2026-asset-allocation) for public background. The scores in this repository belong to this experiment series.
- Japan used [Stock Databox](https://stock-databox.net/data.html) and [EDINET](https://disclosure2.edinet-fsa.go.jp/), including [edinet-wagatoushi](https://github.com/testkun08080/edinet-wagatoushi) and [edinet-asr-fetch](https://github.com/oookakou-ux/edinet-asr-fetch). The [JPX price limit table](https://www.jpx.co.jp/english/equities/trading/domestic/06.html) informed checks on unusually large price moves.
- Hong Kong used quote histories from David M. Webb's [Webb-site database](https://webb-database.com/dbpub/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), aligned to the research stock panel, and company indicators from Eastmoney.
- South Korea used [FinanceData.KR market data](https://github.com/mrbndjuan-prog/marcap/tree/master/data) and [DART disclosures](https://engopendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do).
- Mainland China used [A-share prices](https://github.com/noblechang/a-share-data/releases/tag/FREE_DATA_v0) and [financial report exports](https://huggingface.co/datasets/yifishbossman/financial-analyst-data-full).
- [FRED](https://fred.stlouisfed.org/) supplied exchange rate series DEXJPUS, DEXHKUS, DEXKOUS and DEXCHUS.

Some disclosure dates were estimated. The market mapping, the stock lists and the trading rules are inferences. The providers retain their respective rights. This write-up shares the calculations, assumptions and aggregate findings. It makes no claim of official approval for a particular competition use.
