# Who captures crowded alpha?
**Evidence: S — artificial call auction; not empirical alpha or measured queue speed.**

## Registered results
18 cells × 200 fresh paired seeds (1100–1299), 3,600 paths, 111,600 informed-account rows. 350 auctions (300 evaluation after 50 warmup). Original reference study not retuned or rerun. Independent seed is the inference unit, not trader/order. Pointwise 95% intervals from 5,000 paired bootstrap draws; t p-values two-sided, Holm secondary family. Returns given below in percentage points (pp), P5 in basis points of focal warmup equity. No annualization.

| Study | Estimate | 95% CI | p (adjusted for P2–P5) | Direction / interpretation |
|---|---:|---:|---:|---|
| P1 high–low adoption × first vs random priority | +24.390 pp | [22.725,26.081] | 3.21e−72 | Large interaction; broader rank-regime intervention |
| P2 high–low × first vs last | +27.110 pp | [25.270,29.038] | 3.31e−70 | Narrow focal-rank intervention, endogenously changing later states |
| P3 mean of 31 informed traders high–low, random | +0.139 pp | [−0.332,0.596] | 1.00 | Inconclusive, not proof of equivalence |
| P4 focal-minus-peer excess high–low, random | +0.072 pp | [−1.089,1.257] | 1.00 | Inconclusive |
| P5 signed arrival shortfall high–low, random | +46.47 bp | [27.57,65.03] | 1.15e−5 | Higher signed cost even without fixed priority |

## Where the original surprising result goes

At shallow dealer capacity (4), full adoption leads to mean focal excess +23.37% if first, −3.91% if last, −1.12% if random. Under no synchronized eligible cohort these means are −1.23%, −1.40%, −1.33%. Thus first high−low is about +24.60 pp; random is +0.21 pp. The original crowding study's +25.55 pp was motivation only; this new run reproduces the direction under original priority on new random paths. Random ranking removes most of the measured focal interaction; **rank policy explains a large amount of the model-specific focal outcome**, not an isolated real-market speed effect or an identified fixed-order split. First vs last keeps every other rank ordering unchanged, notwithstanding subsequent wealth/market feedback.

At full adoption, approximately 31 informed traders' mean excess is −1.75% under either first or last and −1.62% under random. Their mean excess does not show the focal advantage. The random high-minus-low cohort contrast is imprecisely estimated near zero. Intermediate adoption (50%) under random has focal excess −10.80% and cohort −2.69%; the response is nonmonotonic and the focal signal remains common throughout. Do not claim the focal is exchangeable with every peer at partial adoption.

![Rank effects](../../reports/figures/priority_interaction.png)

![Distribution and contrasts](../../reports/figures/distribution.png)

## Mechanism: ties and partial fills
Under low adoption/dealer4, focal eligible tied order sides average about 13 across 300 evaluation auctions in all rules. Under full adoption, first/last/random have 201/213/205. The focal submitted/filled shares *on tied eligible sides* average 3,682/3,571 (97.0%), 3,901/79 (2.0%), and 3,742/766 (20.5%) respectively. These ratios of mean quantities are not mean individual fill probabilities. Account balance, future quotes and price feedback make them endogenous. The first-priority focal receives more tied fills and also pays higher modeled signed arrival-price costs; high-adoption costs 1,742 bp (first), −5 bp (last), 398 bp (random) of warmup equity. Costs include only actually filled quantity and do not assess foregone opportunities. Mean total volume declines from 69,684 to 34,036 shares under random. We do not assume synchronized accounts remain economically identical after fills.

Deeper dealer cap 12: the P1 contrast is +23.52 pp [21.99,25.09] descriptive; P2 +29.70 pp [27.74,31.78]. Random high−low cohort excess is −2.70 pp [−3.22,−2.18] descriptive. The primary family is dealer 4 only; cap 12 results support a model-sensitivity question, not another confirmatory test.

## Limits
Primary P1 changes ranks for all agents, while P2 only changes relative rank of focal ID0. Both alter endogenous decisions through fills; neither is a fixed-state decomposition of price, time or information effects. This is a uniform-price call auction with expiring orders. It has no persistent order queue, measured network latency or actual exchange messages. Random tie permutation is a synthetic rule, not a claim about a venue. All results conditional on the original target rules, liquidity, fee rounding, artificial fundamentals, warmup-dependent benchmark and no leverage. Equity weights treatment-specific. No-noise or real-market claims, no general crowd-average alpha identified. No direct counterparty transfer attribution; marked wealth changes and fees recorded account by account but not a causal redistribution decomposition across roles. Price dispersion assessed via path volatility/mispricing. Confidence intervals are conditional on this model, not model uncertainty.

Next: pre-register separate signal-aging and arrival-delay mechanisms (D1), use fresh seeds, and preserve the results above.
