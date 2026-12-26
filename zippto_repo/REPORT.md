# Zippto Night Owl

**Live dashboard:** https://zippto-night-owl-gtprjhzlxjqsyxl8xt3njr.streamlit.app/

## CFO memo
**Decision:** Stop free night delivery now. Close nights in Gurugram and Hyderabad. Keep Bengaluru and Mumbai with the ₹25 fee for an 8-week test with a break-even gate.

**Evidence** (28 Sep to 22 Nov)
1. Night orders lose ₹21.52 each (day earns ₹97.17): about ₹6.3 lakh in 8 weeks. After refunds, the loss is ₹34.44.
2. Gurugram (−₹50.65) and Hyderabad (−₹52.14) account for about ₹5.3 lakh of that. Bengaluru (−₹1.77) and Mumbai (−₹9.41) are near break-even.
3. Free delivery raised night orders per user 14.85%, but cut night margin per user by ₹12.48 and total margin by ₹7.47 (95% CI ₹1.16 to ₹13.77). The weekly lift fell from 37% to 0%.

**Risks:** 8 weeks is short. The experiment tests the fee, not whether night opening builds a habit. Closing two cities may lose customers, which this data can't measure. The Bengaluru and Mumbai improvement from charging everyone is an estimate, because volume would fall.

**Gate:** keep a city only if its night margin per order is at least zero after 8 weeks.

## Data quality
| Issue | Rows | Fix |
|---|---|---|
| Duplicate orders (app and legacy_pos copies) | 3,702 | Keep one per order_id and status |
| City spelling variants (raw) | 102,359 | Map to 4 names |
| UTC timestamps (raw) | 102,224 | Add 5h30m |
| Test orders (raw 917) | 900 after de-duplication | Removed |
| Negative refund rows | 10,005 | Join to the order after removing `-R`; not counted as orders |
| Cancelled orders | 8,661 (+30 test) | Excluded |

Rows: 340,249 raw → 336,547 de-duplicated → 335,647 non-test → 316,981 delivered.

## Unit economics
Margin = 22% × (GMV − discount) + delivery fee − rider − ₹7 packaging − night store cost (₹2,300 × 896 store-nights = ₹20.6 lakh). Night orders earn about ₹48.7 before store cost, which is ₹70.2 per order. At that margin a store needs about 47 orders a night; it averages 33. Refunds are left out of the headline, following the cost sheet's revenue definition. By hour band and city: see the dashboard.

| Hour band | Bengaluru | Gurugram | Hyderabad | Mumbai |
|---|---|---|---|---|
| 00-04 | -1.8 | -50.7 | -52.1 | -9.4 |
| 04-08 | 100.9 | 95.8 | 99.9 | 96.6 |
| 08-12 | 97.2 | 98.5 | 96.5 | 97.8 |
| 12-16 | 99.6 | 99.0 | 98.0 | 98.5 |
| 16-20 | 97.0 | 98.3 | 97.9 | 97.3 |
| 20-24 | 94.4 | 95.4 | 95.7 | 95.5 |

| Per order since launch (₹) | Night | Day |
|---|---|---|
| GMV | 475.08 | 575.30 |
| Discount | 10.84 | 11.73 |
| 22% of (GMV − discount) | 102.13 | 123.99 |
| Delivery fee | 11.58 | 15.00 |
| Net revenue | 113.71 | 138.99 |
| Rider | 58.00 | 34.81 |
| Packaging | 7.00 | 7.00 |
| Night store cost | 70.23 | 0.00 |
| **Contribution margin** | **−21.52** | **97.17** |

## Experiment
Split 21,098 / 20,902 (SRM p=0.34). Pre-launch orders per user are balanced (p=0.83), as is city mix. Conversion, night AOV and day orders show no significant difference. Night orders per user: +0.097 (95% CI 0.067 to 0.126). Full output: `experiment.py`. The fading lift is consistent with a novelty effect.

| Metric (per assigned user) | Free | Control | 95% CI of difference | p |
|---|---|---|---|---|
| Conversion (any night order) | 21.5% | 21.2% | -0.4 to 1.1 pts | 0.38 |
| Night orders | 0.747 | 0.650 | 0.067 to 0.126 | <0.001 |
| Night AOV (₹, ordering users) | 473.9 | 474.3 | -6.4 to 5.6 | 0.88 |
| Night margin before store cost (₹) | 27.8 | 40.3 | -14.2 to -10.8 | <0.001 |
| Total margin before store cost (₹) | 364.4 | 371.8 | -13.8 to -1.2 | 0.02 |

Weekly lift in night orders, weeks 9 to 16: 36.6%, 27.2%, 12.0%, 14.4%, 10.2%, 12.5%, 7.5%, 0.0%.

One imbalance: 86.8% of the free group had ordered before launch, against 85.8% of control (p = 0.002). Adjusting for pre-launch orders leaves the night-order lift at +0.097 and the total margin difference before store cost at −₹7.06 (95% CI −₹12.23 to −₹1.89).

## Bonus: do night users order more by day?
Night users placed 3.44 day orders each since launch, the same as all other assigned users (3.44, including those with none). This is descriptive, not causal.

## Bonus: 4-week night demand forecast

| Week starting | Forecast night orders |
|---|---|
| 23 Nov | 3,570 |
| 30 Nov | 3,570 |
| 7 Dec | 3,570 |
| 14 Dec | 3,570 |

Method (`forecast.py`): average of the last 28 days, adjusted for day of week. Backtest on the last 14 days: 3.2% average daily error. Daily uncertainty is roughly ±35 orders, and likely wider further ahead. It assumes the current offer continues; ending free delivery would probably lower demand. It does not model holidays or trend.

## AI judgment
- AI (Claude) wrote the cleaning SQL, analysis, dashboard and this draft.
- Error: its first refund join ignored the `-R` suffix and reported a 0% refund rate. The impossible result exposed it; the corrected rates are 1.81% day and 2.72% night.
- Also wrong: AI gave old Q2 values as the expected answer, and first split night store cost equally across cities.
- My own checks: I ran the cleaning, the 12 questions, margin and experiment in my own Colab notebook (zippto_night_owl_analysis.ipynb, code supplied by AI); the results matched.
- Also wrong: AI's first day-order comparison (3.44 vs 3.62) left out users with no orders, and its balance check missed the pre-launch ordering share.
