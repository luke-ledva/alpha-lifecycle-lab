# Interview guide
**30 seconds:** I asked whether a prior synthetic crowding gain was genuine to an average informed investor or an allocation artifact. I kept agent identity and forecast fixed, varied first/last/random rank at the matching boundary, and ran 3,600 new paired paths. The first-versus-random adoption interaction was +24.39 pp, while the informed cohort's random-rank contrast was +0.14 pp with a CI spanning zero. It demonstrates a large matching-policy dependence inside the model, not real-market alpha.

**Why not a real speed study?** Call auction orders expire each tick. There is no queue age, measured network delay, message races or actual exchange match. First and last differ in focal rank only; random also changes peer ranking. Future decisions respond to prior fills, so even first-last isn't a fixed-order decomposition.

**Mechanics:** candidate clearing maximizes matched volume, minimizes imbalance/distance then chooses lower tick; price first, rank second. Cash/share reserves enforced pre-match. Permute order arrays only, inverse fill vector. Economic IDs stay stable for random innovations and accounts. Fees and lender accounts reconcile.

**Inference:** 200 independent markets per cell, paired seeds across policies, not 111,600 independent traders. 5,000 paired seed resamples; Holm P2–P5. Dealer12 exploratory. Null cohort effect isn't proof of equivalence.

**Next:** separate stale observations from actual delayed order delivery with causal clock and reservation rules. No conversion of auction ticks to milliseconds or claims of live profitability.

## Phase 3 — information versus execution

**30 seconds:** I extended my synthetic market to distinguish forecast accuracy from when the original order actually arrives. Across 20,800 new paired paths, the registered faster/noisier profile beat a slower/more accurate one by 17.90 pp of marked excess in the specified market. The precise profile had threefold lower decision-state RMSE, but after two ticks its arrival sign accuracy was close to the immediate noisy profile; fills and turnover also changed. This is explicitly a policy-bundle comparison, not a real-world latency return estimate. The secondary interaction of precision with delay was inconclusive.

**What makes this different?** A new order made from old observations (D1), an immutable old order delivered later (I1), and rank among equal-priced orders (P1) are three separate interventions. Cash/inventory are not reserved until delivery; the old limit and desired quantity are never repriced. A delivered stale instruction may lose its opportunity or be clipped. Warmup and pending orders have different denominators, and implementation shortfall decomposes into decision-to-arrival plus arrival-to-clearing with the same decision notional.

**Why believe the experiment?** Exact P1 reference in 300 full development paths, independent scalar replay for 1,050 auctions, preserved seeds and frozen specification, 90 simultaneous paired comparisons, independent post-lock audit. A summary-column collision was discovered and repaired without rerunning simulation; original artifacts and correction manifest retained.

**What can't I claim?** Synthetic markets are not live markets. No real timing calibration or tradeable alpha, no proof that speed alone causes the difference. Both informed-cohort endpoint returns are negative and no-information controls are unfavorable. The peer response, endogenous benchmark, model structure and risk matter. The next study could ask whether an adaptive allocation policy beats a fixed rule with fresh seeds rather than choosing whatever looked best on this locked grid.
