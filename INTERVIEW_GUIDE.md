# Interview guide
**30 seconds:** I asked whether a prior synthetic crowding gain was genuine to an average informed investor or an allocation artifact. I kept agent identity and forecast fixed, varied first/last/random rank at the matching boundary, and ran 3,600 new paired paths. The first-versus-random adoption interaction was +24.39 pp, while the informed cohort's random-rank contrast was +0.14 pp with a CI spanning zero. It demonstrates a large matching-policy dependence inside the model, not real-market alpha.

**Why not a real speed study?** Call auction orders expire each tick. There is no queue age, measured network delay, message races or actual exchange match. First and last differ in focal rank only; random also changes peer ranking. Future decisions respond to prior fills, so even first-last isn't a fixed-order decomposition.

**Mechanics:** candidate clearing maximizes matched volume, minimizes imbalance/distance then chooses lower tick; price first, rank second. Cash/share reserves enforced pre-match. Permute order arrays only, inverse fill vector. Economic IDs stay stable for random innovations and accounts. Fees and lender accounts reconcile.

**Inference:** 200 independent markets per cell, paired seeds across policies, not 111,600 independent traders. 5,000 paired seed resamples; Holm P2–P5. Dealer12 exploratory. Null cohort effect isn't proof of equivalence.

**Next:** separate stale observations from actual delayed order delivery with causal clock and reservation rules. No conversion of auction ticks to milliseconds or claims of live profitability.
