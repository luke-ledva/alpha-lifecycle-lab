# I1 results — information quality versus delayed instruction delivery
**Evidence S, synthetic only · 20,800 locked paths · 104 cells × 200 paired independent markets.**

## Executive result

At full adoption, dealer cap 4 and random rank, the registered faster/noisier profile A (q=1.5, d=0) has mean marked net excess +10.57%, versus −7.33% for the more precise/slower profile B (q=.5, d=2). The paired difference is **+17.90 percentage points** (95% bootstrap CI +16.21 to +19.66, paired t p=1.07e−50). This is a composite contrast between two policies in one synthetic economy, not an isolated speed effect or evidence of live profitability. B improves decision-state RMSE threefold but much of that information advantage decays by arrival. A executes more and incurs materially higher costs and turnover; its positive net excess is not shared across the informed cohort.

| Contrast | Estimate (pp) | 95% pointwise interval (pp) | MCSE (pp) | p | Holm secondary p |
|---|---:|---:|---:|---:|---:|
| I1 A−B | 17.90 | [16.21, 19.66] | 0.88 | 1.07e−50 | — |
| I2 delay × precision | 0.62 | [−0.90, 2.16] | 0.77 | .4205 | .4205 |
| I3 A−B at L12 minus L4 | 1.85 | [0.70, 3.31] | 0.67 | .00635 | .01269 |
| I4 A−B first minus last | 0.43 | [0.16, 0.75] | 0.15 | .00415 | .01244 |

I2 does not establish differential delay penalties by precision at these levels; lack of evidence is not proof of equivalence. I3 and I4 show moderation within the synthetic rule set, including endogenous responses; fixed first vs last preserves relative canonical peer ordering, not identical order flow.

## Mechanism
| Metric (mean across seeds) | A faster/noisier | B slower/more precise |
|---|---:|---:|
| Focal excess | +10.57% | −7.33% |
| Decision RMSE (latent-state units) | .007479 | .002493 |
| Arrival RMSE | .007479 | .004926 |
| Decision sign accuracy | 68.83% | 85.39% |
| Arrival sign accuracy | 68.83% | 69.13% |
| Desired arrival shares | 5,370.75 | 5,074.24 |
| Filled shares | 3,830.88 | 1,451.50 |
| Turnover / opening equity | 18.91× | 7.34× |
| Fees (synthetic dollars) | 57.91 | 21.84 |
| Decision-to-arrival cost (bp of warmup equity) | 0.00 | 67.92 |
| Arrival-to-clearing cost (bp of warmup equity) | 1,879.93 | −498.74 |
| Decision-to-fill cost (bp of warmup equity) | 1,879.93 | −430.82 |
| Informed-cohort mean excess | −1.50% | −1.42% |
| Worst 5% mean focal excess (10 paths, descriptive) | −6.51% | −17.97% |

Positive signed cost is adverse; negative is favorable relative to the relevant mark. B's favorable arrival-to-clearing cost does not guarantee higher net return: differences in quantity, missed fills, timing, turnover, mark path and subsequent behavior all matter. Costs already sit in net wealth; no double counting. Precision changes correlations, aggressiveness and feedback, not just measurement error. B's decision accuracy improves but arrival accuracy is nearly the same as A. Holding a stale instruction fixed is different from generating a new order at current assets and price using a stale observation (D1).

## Frontier
Against the q1,d0 reference in each adoption/liquidity stratum: **12 robust positive, 73 robust negative, 5 inconclusive**, six references by mathematical identity. At zero adoption no nonreference cell is robust positive. At adoption .5 and 1, three positives at each dealer cap are all zero-delay cells. Nine neighboring delay0→1 comparisons at fixed q, adoption, dealer have robust opposite signs:
- adoption .5, cap4: q1.5 and q2; cap12: q.5, q1.5 and q2;
- adoption 1, cap4 and cap12: q1.5 and q2 each.

These are brackets between tested policies, not continuous break-even delays, universal thresholds or an endorsement of a particular q. Comparisons use approximate simultaneous 95% paired t bounds across all 90 nonreferences, pointwise bootstrap bounds shown separately. No evidence pooling or interpolated thresholds. See [all frontier cells](../../results/i1_locked/frontier.csv), [full corrected means/counts and risk diagnostics](../../results/i1_summary_corrected/summary.csv) and [per-seed results](../../results/i1_locked/seed_metrics.csv).

![Discrete frontier](../../reports/figures/i1_frontier.png)

## Registered no-information controls

| Placebo | A excess | B excess | A−B (descriptive pp) |
|---|---:|---:|---:|
| None | +10.57% | −7.33% | +17.90 |
| Remove focal latent state only | −25.36% | −18.20% | −7.16 |
| Remove all informed latent state | −4.38% | −3.41% | −0.97 |

Common signal noise still moves endogenous prices and background fundamental-value agents continue observing value. These descriptive controls are not additional tested hypotheses. In particular the faster profile's positive marked excess reverses when its actual latent-state component is removed; the exercise does not separate every channel or establish empirical predictability.

## Integrity and limitations
Frozen commit 13e71d6; first locked attempt completed in 155.85 seconds, no reruns or seed extension. Original output and manifest are preserved, including a summary-only schema bug detected by verifier: decision_accuracy_n and arrival_accuracy_n collided with finite-path-count column names in all cells (mean 300 opportunities rather than 200 paths). The derived corrected summary uses _finite_n, is reconstructed from the unchanged seed CSV and has a separate hashed provenance manifest. All point estimates, intervals, p-values, classifications, source and raw seed outputs unchanged. No hidden adjustments.

Model-conditional approximate inference, not validation against observed markets. Synthetic tick, no persistent queues or network latency statistics; finite-horizon benchmark is not risk matched; no per-counterparty attribution or exhaustive locked account ledger. Observed no-information controls and cohort mean underperformance qualify focal gains. Research estimates concern registered conditions only. See [design](DESIGN.md), [methods](METHODS.md), [audit](../../AUDIT.md) and [reproducibility](../../README.md).
