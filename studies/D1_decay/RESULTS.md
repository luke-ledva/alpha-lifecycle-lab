# D1: Does competition shorten the statistical half-life?
**Evidence S: synthetic stale-information intervention.** This is not measured execution delay, historical BTC evidence, or a tradeable signal. 84 registered cells × 200 fresh paired seeds, 16,800 paths; 350 auctions (50 warmup); 269 matched markout decisions per path. First run 136.83 seconds. No locked rerun.

## Registered outcomes
All estimates in bp: D1, D2, D4 mean signed log markout per common opportunity; D3 cumulative focal marked excess scaled per all 300 evaluation opportunity ticks. Intervals are paired percentile bootstrap over 200 seeds, not individual trades. Secondary p values Holm-adjusted.

| Contrast | Estimate | 95% CI | p / Holm p |
|---|---:|---:|---:|
| D1 age4−age0 high−low adoption, fixed hold H16, phi .8 | +17.69 | [9.62,25.04] | 9.36e−6 |
| D2 age effect phi .95−.2, high adoption | −31.51 | [−56.59,−12.12] | .00693 |
| D3 age effect high−low adoption, normalized focal net excess | +0.644 | [0.293,1.004] | .000811 |
| D4 fixed-deadline interaction minus fixed-hold interaction | −35.50 | [−39.18,−31.93] | 9.17e−47 |

At phi=.8 and H16, stale observations degrade markouts at low and high adoption but the decline at age4 is smaller at high adoption: low −66.41 bp (144.30→77.88), high −48.72 bp (247.78→199.06). D1 is the paired difference in these losses. Half-value bracket low [4,8] vs high [8,16] synthetic auctions. At half adoption [4,8]. This contradicts a simple prediction that crowding necessarily erodes measured opportunity faster. It is a joint intervention on information age and market feedback, not a calibrated market half-life.

![Aging curves](../../reports/figures/d1_aging.png)

## Statistical opportunity is not modeled profitability

At phi=.8, low adoption, zero-age markout +144.30 bp over H16, but focal net marked excess −1.26% across 300 evaluation auctions. At full adoption the zero-age markout is +247.78 bp while net excess −1.38%. At age4 the net excess is −8.77% low and −6.96% high. Age 16 produces −19.49% low and −14.22% high. D3 (0.644 bp per opportunity difference-in-differences) describes a **less negative** deterioration, not positive returns. Markout is a signed direction diagnostic on predecision marks and includes the current auction; no guarantee the trader could enter at prior mark or exit without cost. It is neither a strategy return nor denominator-compatible with cumulative excess.

A striking diagnostic is the no-information placebo at full adoption: +59.84 bp age0 H16 signed markout even with latent predictive state removed from informed forecasts. Low adoption placebo −0.35 bp. Shared noise alone can influence the endogenous mark when agents trade that noise; markout is partly a price-impact/feedback diagnostic. The placebo result is therefore not evidence of real alpha. At full placebo adoption the first sampled half-response is not observed through age16; at low adoption it is undefined (negative reference). Other half-life classifications are published, including nonmonotonic and censored curves.

The unchanged d0-path stale-direction diagnostic separates the act of scoring delayed forecasts from the market response to actually trading stale observations: age4 fixed-path H16 low −115.10 bp vs endogenous aging +77.88 bp, high fixed-path +14.07 bp vs endogenous +199.06 bp. These are different estimands. Changing the agents' decisions alters prices; do not estimate a universal decay rate from one curve.

![Persistence](../../reports/figures/d1_persistence.png)

The fixed-deadline comparison has different exposure lengths by construction and can reverse apparent relative aging effects. D4 is strongly negative; this does not independently identify natural decay. Likewise phi changes conditional future fundamental dynamics and total log-fundamental drift variance, even though stationary state variance is held fixed in design. Interpretation confined to model.

## Bridge to actual replay research (separate evidence D)

The A13 order-book half-life study ([source](https://github.com/luke-ledva/order-book-alpha-research/blob/08abe5e/reports/ALPHA_DECAY.md)) is an already seen four-hour chronological comparison on recorded BTC/USD. The 18 public aggregate rows for OBI5, horizon 5s, deadline/hold are imported via fixed Git blobs only. A13 zero-delay fixed-deadline signed midpoint markout 0.5277 bp declined to 0.4602 bp at 250ms and 0.2062 at 2s; modeled execution economic outcomes differ, and nonzero-fee cases were negative. A13 time-based simple midpoint markout and D1 log signed prior-mark outcomes are not the same estimand or unit-clock. No raw/private tape or new A12/E3 observations read. Dashboard shows two separate panels; no fitted conversion or pooled inference. This integration is methodological, not an empirical validation of D1.

## Limitations and next study

Only stale observation (whole state+noise) is varied across all informed accounts. No realistic delayed delivery, order queue, cancellation, liquidity reservation across auctions, or executable entry at predecision mark. The original artificial decision policy, noise, dealer size, turnover and price collar are not calibrated. Random priority removes deterministic focal rank but not differences in signal assignment at partial adoption. Benchmarks depend on warmup. No real returns or financial recommendations are asserted. Need a separately registered arrival/latency engine or explicitly observational-age accuracy frontier before Phase 3.
