# ALPHA LIFECYCLE LAB — PHASE 3 PRD
## The Economic Value of Information vs. Execution Speed
**Owner:** Luke Ledva | **Study ID:** I1_information | **Version:** 1.0, proposed 2026-12-29  
**Repository:** `alpha-lifecycle-lab` | **Evidence class:** S (synthetic)  
**Status:** execution-ready proposed requirements; not a frozen experiment until the design review and feasibility gate are completed.

## 1. BLUF

**Research question: Under what conditions can a faster trader with inferior information outperform a slower trader with superior information?**

Build the next flagship study on top of the existing audited Alpha Lifecycle Lab, not a separate trading backtester. The contribution is a controlled experiment separating information noise, actual simulated transmission delay, same-price allocation rank, competing synchronized demand, and dealer liquidity in an endogenous market.

Prior research (repository revision 1e2a358, verify on execution):
- P1: 3,600 synthetic paths; the high-minus-low adoption effect was 24.39 percentage points larger for first-priority than random allocation. This establishes allocation-policy dependence, not empirical speed. The randomized cohort contrast was inconclusive.
- D1: 16,800 paths; stale observations changed endogenous markouts and profitability differently. Common uninformative noise could produce positive markouts through endogenous repricing. D1 did **not** model transmitted orders arriving late.
- A13: previously seen recorded BTC/USD replay, published aggregates with distinct receipt-clock hypothetical latency. Do not use A13 milliseconds as a conversion for artificial auction ticks, nor read the prospective A12/E3 datasets.

Phase 3 must build a genuine causal **simulated instruction-arrival mechanism** before claiming anything about execution delay. The output is an uncertainty-aware, model-specific information-versus-delay frontier. Null, opposite and nonmonotone results are acceptable. No live orders, paid data or compute, actual trading recommendation, dollar valuation of real technology, venue-latency calibration, or claim of academic firstness.

## 2. Product and deliverables

Within the existing repository create:
- `studies/I1_information/DESIGN.md`, `RESULTS.md`, `AUDIT.md`; exact frozen design and amendment log.
- `configs/i1.json`; machine-readable factor grid, contrasts, clocks, seed ranges, fees, baseline and preregistered quality gates.
- An independently versioned arrival engine, reusing and attributing the MIT P1 reference without altering original P1/D1 engine or results. Shared pure helpers only where baseline equivalence is demonstrable.
- `scripts/run_information.py`, `verify_information.py`, demo and figures; independent result reconciliation not importing production simulation.
- `results/i1_locked/` with source/output hashes, complete synthetic paired seed-level metrics, primary/secondary estimates, frontier table, diagnostics, manifest. Public small dev fixtures with actual message and ledger histories; no private tape.
- Research paper/note, integrated evidence-labeled dashboard tab, README/findings, data dictionary and interview guide. Preserve the previous studies and report comparisons only with compatible semantics.
- Tests, lint, typing, portable full-history CI, clean checkout reproducibility, MIT attribution, independent design/code/post-results audits.

## 3. Causal mechanism: message arrival rather than stale observations

### 3.1 Reference economy

Preserve P1's independently audited 60-account, 350-auction synthetic market (50 warmup; 300 evaluation). Unlevered, original price collar/tick, finite cash/inventory, initial resources, fees, clearing objective, target-position mapping, heterogenous background agent policies and latent AR coefficient .8 / innovation .003. Same seed/channel/economic ID random streams. Focal account ID 0 is the only agent whose signal noise scale and instruction delay vary; other informed peers receive the original current signal, with common adoption 0/.5/1. All other order instructions arrive in their own decision auction. Random equal-price allocation rank remains reference; no actual arrival-time advantage within the same auction unless explicitly changing the registered rank policy sensitivity. No leverage or new borrowing in MVP.

For focal q in {.5, 1, 1.5, 2}, observe current state plus q times original .005 shared-noise component (retain original common stream and underlying state; q=1 exact). Lower q means less noise, not proven real prediction accuracy. Lower noise also modifies realized signal correlation and may change trading intensity; not an isolated manipulation of forecast RMSE independent of all other quantities. Record realized state RMSE and signed-direction accuracy against current latent state at decision; also report RMSE relative to current state at arrival as an ex-post diagnostic only, and focal/peer forecast correlation. State z is not an observable live target; model-defined diagnostic. Report calibration, coverage, score dispersion and sign ties separately. No latent truth used for trade decisions except indirectly through permitted noisy signal.

### 3.2 Exact clock and state machine

Auction t runs as follows:
1. Prior clearing mark P_t and current account state are available at boundary t. Advance latent state and generate permitted contemporaneous noisy observations as in P1.
2. At decision t, every account forms original limit price and desired share quantity using its **decision-time** available cash/shares/last mark and current noisy observation. Focal creates a message with economic ID, decision ID t, scheduled arrival t+d, direction, integer desired quantity, integer limit, decision price P_t and observation hash. Include abstentions as zero-quantity messages for accounting. No future state enters calculations.
3. Focal delay d is fixed {0,1,2,4} auction boundaries per world. Store message intact in a FIFO delivery buffer; no replacement, relative-price recentering, re-estimation, or use of arrival-time signal/history in the submitted limit/desired quantity. Other agents arrive at t. In each auction at most one focal instruction is due (fixed delay). If no due instruction (first d ticks), focal submits zero. The new instruction at t is not delivered early.
4. At scheduled arrival, reserve actual current available cash/shares; apply existing collar and fee-inclusive affordability logic. No venue reservation during in-transit period (messages not outstanding at venue). Previous messages may have filled before arrival, so actual balance may clip stale instruction quantity. Distinguish no message, abstention, out-of-collar, cash/inventory clipping, eligible order, and unfilled/partially filled. Market order is not invented for expired or unfilled instruction. Report multiple in-transit commitments without treating them as reserved positions. Arrival order can never exceed its original desired quantity, actual resources or collar.
5. Exchange clearing: price/quantity eligibility, volume-maximization, imbalance/distance/tick tie-breaking unchanged. Apply independently keyed same-price allocation rank; invert exchange permutation before settlement. This is discrete delivery delay across auction boundaries; orders delivered together do not have persistent continuous-LOB time priority. Do not claim actual milliseconds or exchange race behavior.
6. Match/settle at most current eligible quantity, fees, inventory, exact cash/share conservation. Orders expire at auction boundary after matching; no residual order carries over. Publish P_(t+1) after matching. No forced terminal fills; preserve pending-message inventory separately at horizon.
7. End t=349 after settlement. Messages scheduled after final clearing remain unarrived, not filled, no fees or P&L, report counts/quantity and remaining latency. Warmup messages formed at t<50 may arrive during evaluation; retain these and disclose carry-in. Economic metrics are marked-equity change from boundary 50 through boundary 350. Opportunity-normalized rates for decisions t=50..349 separate from arrival-window flow rates; never divide incoming fills by wrong decision cohort. Report both decisions/arrivals attribution, pending carry-in/out. Include every decision tick; no future-fill conditioning of outcomes.

Implement an independent scalar event-list reference fixture (hand-built orders) that verifies pending messages, arrival schedule, clipping, no early/duplicate delivery, no reprice, expiry, settlement and terminal accounting. Test one order after another while earlier messages pending; order generated with enough cash but cannot afford on arrival; both buy/sell, zero quantity and collar failures; terminal pending; delayed messages crossing warmup; random rank permutation invariance. Preserve decision price separately from arrival prior mark and clearing fill price. For a filled signed quantity, decision-to-arrival revaluation plus arrival-to-fill price deviation equals full decision-to-fill deviation; these are cost diagnostics embedded in filled cash outcome, never subtracted twice. No imputed execution on nonfills.

### 3.3 Baselines and gate

At q=1,d=0 random rank, every original economic trajectory and existing metric must match P1 across all adoption/dealer settings and development seeds (exact integer trace; existing numerical tolerance). At lag0 first/last same-price sensitivity reproduce reference rank behavior. Perturb any future innovation and prove earlier decisions/arrival state and clearing prefix unchanged. Test batch/seed group invariance. Verify exogenous fundamental trajectory identical across precision/delay cells sharing seed, not just statistics. Validate that order generations, arrivals, due counts, no-arrivals, abstentions, fees and fills independently reconcile. No locked runs until independent reviewer verifies causal boundary. If actual delayed-arrival implementation fails, stop and label blocker; do not substitute D1 stale signal, relabel it speed, or promote results.

## 4. Experimental design (register exact final settings before locked run)

### 4.1 Core factorial

| Factor | Grid |
|---|---|
| Focal signal noise scale q (lower=less noise) | 0.5, 1, 1.5, 2 |
| Focal instruction arrival lag d (auction ticks) | 0, 1, 2, 4 |
| Assigned synchronized eligible cohort p | 0, 0.5, 1 |
| Dealer per-side quantity cap L | 4, 12 |
| Allocation rule | random reference |

96 cells. Same focal ID, economic roles and independent exogenous streams across paired **separate economies**, NOT two probes simultaneously competing with changed aggregate supply. All baseline paths remain intact. At q=1,d=0 the reference is precisely the prior P1 rule; q and d only change focal.

Predeclared additional priority sensitivity: at p=1,L=4, evaluate both endpoint profiles A=(q=1.5,d=0) and B=(q=.5,d=2) under fixed focal first and fixed focal last, 4 extra cells. First-v-last preserves other agents' relative order; first-v-random would change all ranks, avoid claiming only focal rank. Predeclared placebo at p=1,L=4, random: profile A and B with latent signal state removed only from focal observation, and A/B with latent state removed from all 31 informed observations (keep background agents/fundamentals intact): 4 extra cells. Common noise may still move endogenous prices; do not interpret placebo markout as independent information. Total proposed 104 cells. If compute infeasible, register amended scope on development **only** before locked run, preserving primary and explicit sensitivity/omission list.

### 4.2 Seeds
Separate new namespaces: dev 3000–3049, validation 3050–3099, locked 3100–3299 (200 paired independent worlds per cell, proposed 20,800 paths). Immutable seed count at lock; record feasibility profiling and precision rationale before evaluation; no extension for significance. Zero trade worlds retained. Gate only accounting, causality, baseline, valid finite required metrics, aggregate nondegenerate activity, full seed/role/clock coverage. Unique results directory per split. Save first attempts, including failed gates. Calibration or implementation amendments only before lock; any material correction after lock requires preserved original artifacts and full disclosure, not a new unspent test.

## 5. Registered estimands and inference

Let R(q,d,p,L,r) be per-seed focal marked net excess over all 300 evaluation auctions using previous model's 50/50 virtual benchmark rebased at warmup; a fraction, report pp. Warmup prices and starting equities can differ endogenously; not a risk-matched or real return measure. Gross return, actual marked P&L and benchmark separately, fees/shortfall (already reflected in net), trade volume, turnover, drawdown and 5% tail metrics. No annualization. Use same seed differences and path-level uncertainty, not orders, agents or bootstrap replicates treated as independent trials.

Define A=less precise faster (q=1.5,d=0), B=more precise slower (q=.5,d=2), default p=1,L=4, r=random.

| ID | Primary/secondary paired estimand | Research interpretation |
|---|---|---|
| I1 | R(A) − R(B) | Does the faster/noisier profile or slower/less-noisy profile win in this specified synthetic setting? |
| I2 | [R(.5,2)−R(.5,0)] − [R(1.5,2)−R(1.5,0)] at p=1,L=4,random | Precision moderates the effect of delay; conditional intervention not fixed-order effect |
| I3 | [R(A)−R(B)] at L=12 minus L=4, p=1,random | Dealer liquidity moderates the speed/precision trade-off |
| I4 | [R(A)−R(B)] first rank minus last rank, p=1,L=4 | Relative focal rank moderates the trade-off; includes market feedback |

All two-sided paired tests; no target sign required. I1 sole primary. Secondary Holm correction I2–I4; preserve undefined tests from constant differences; correction includes all three family members, undefined p treated conservatively for multiplicity and displayed undefined. 5,000 paired seed bootstrap draws keyed 20261231, 95% percentile intervals and Monte Carlo SE, paired two-sided t p-values conditional on simulation (not empirical causality). For constant pair vector p undefined, show estimate and degenerate interval. All path metrics retained. Tail statistics described with bootstrap uncertainty where reliable (200 seeds only ~10 in tail), no hidden winsorization. Report all cells, curves, no-information and liquidity sensitivity; no p-hacking.

## 6. Research frontier

Fix reference profile q=1,d=0 within each p,L at random rank; for each candidate q,d,p,L report paired R(candidate)−R(reference), not each absolute return. Compare same seeds and units. Self-reference exact zero by identity, not evidence of equivalence. Report mean and pointwise intervals; create **simultaneous** familywise 95% inference for the nonreference grid (all 90 comparisons), using predeclared Bonferroni-adjusted analytic paired t intervals if feasible; note these approximate model-conditional intervals and the 5,000 draws may be inadequate for tiny bootstrap quantiles. If a variance degeneracy appears, explicitly classify uncertainty as unresolved unless mathematical identity; no deletion. Keep classification conservative: positive if lower simultaneous bound >0, negative if upper <0, otherwise inconclusive. Report actual mean and interval rather than binary optimization. Plot heatmaps by adoption and liquidity, x delay ticks, y noise scale, with observed discrete cells drawn distinctly. Indicate bracket only when neighboring tested levels have robust opposite signs; allow multiple crossings, no monotonic interpolation, no extrapolated break-even delay, no dollars or production latency. Do not select a winning policy from locked results and then claim confirmation. Report risk/turnover/fees, fills and slippage alongside each performance cell.

## 7. Mechanism diagnostics

For each path/role and appropriate clock:
- latent signal noise RMSE (decision and arrival), sign accuracy conditional on nonzero latent target and signal; ties/counts; marginal variance/correlation with common peer scores; same fresh standardized draws.
- decision attempts, abstentions, desired quantity; in-flight counts/delivery lag audit; arrival reasons, actual reserved/submitted quantity, eligible/tied fills, partial fills, matched volume, unfilled and terminal pending; clear message ID lineage. Counts include zero decisions, don't divide across different cohorts.
- signed decision-to-arrival and arrival-to-clearing deviations (filled qty × direction, integer cents; sum equals decision-to-fill), per warmup equity and per filled reference notional with undefined zero denominators. Missed opportunities separate, no fictional fills.
- cohort-wide and peer mean/wealth-weighted excess, focal-peer gap, price volatility, mark/fundamental deviation, inventory and drawdown. Other roles remain fixed but may react to changed execution; distinguish focal vs economy.
- optional separate replay score of focal **same stored instruction** on unchanged reference price path (not executed P&L or causal identification). No compare to D1 as numerically identical; observation aging forms a new order with current ledger, instruction arrival preserves old limit/quantity.
- If q=.5 improves state RMSE but forecast precision has adverse fill/turnover effect, report both. If faster wins under one market regime and loses another, show uncertainty. No implied universal speed–accuracy substitution.

## 8. Engineering and integration

Build on P1 rank wrapper and unchanged ledger/auction. Independent implementation/inspection of arrival clock. Do not copy external simulator code or touch existing locked sources. Version schemas (study, evidence, seed, decision tick, arrival tick, fill tick, price/unit, qty, reason, leg costs, benchmark, output hashes). Use existing contract to reject mixing synthetic tick with A13 receipt-clock ms, and replay markout with causal simulation outcomes. No live exchange/data collection required. No A12/E3 freeze-file changes or prospective data reads. Hash original design freeze docs read-only before and after. Use only tracked public aggregates if referencing previous studies. Existing 20,400 locked paths remain historical result artifacts; fresh seeds for I1. Source citation and attribution checked; verify relevant queue value, speed races and batch-auction research from primary papers (Budish–Cramton–Shim, Moallemi–Yuan, Aquilina–Budish–O'Neill) and compare ABIDES/HftBacktest scopes; no novelty or performance superiority unsupported by evidence.

## 9. Quality gates and release

1. Phase 3A: inspect repo and master; finalize and independently audit design/clock before experiments; register source, seeds, metric unit/cohort and inference.
2. 3B: implement causal delivery, exact original baseline tests and scalar ledger reference; independently audit implementation. Include tests for paired stream, delay, no-arrival, reservation, partial fills, no-trade, warmup, terminal, cost identity and future perturbation. Focus on correctness, not optimize first.
3. 3C: development/validation only; profile CPU/disk and avoid recording contention; freeze exact config and code commit after numerical gates. Run locked first attempt once with checkpoints; outputs immutable. Local CPU, no paid services. Cancel or pause if resource pressure threatens existing prospective collection.
4. 3D: independent post-lock verification of complete seed×cell coverage, bootstrap/t/Holm and simultaneous frontier, score and ledger arithmetic, message conservation and stored hashes; reports and re-runnable demo; independent reviewer may not modify primary code/results. If reviewer unavailable, disclose and do not promote new headline.
5. 3E: publish audited work to **existing** Alpha Lifecycle Lab GitHub, not a new repo; all local tests + lint/mypy + clean clone + remote CI, no private data or keys, no forced push. Keep unrelated repos untouched. Report initial failures, repairs and original/fixed outcome lineage; stop on auth block. Existing user authorization includes independent agents, local compute and publication after quality gates, but no new expense. No need for user micro-approval. Updates at actual milestones and actual running jobs; no implied background jobs.

Dashboard: native axes and evidence labels; profiles A/B plus full grid and interval overlay; causal clock trace viewer (decision, delivery, reservation, expiry, settlement), mechanism diagnostics, ranks and conditions; distinguish observed versus modeled and no threshold; previous P1/D1/A13 panels remain. Include paper with methods, exact outcomes, nulls, limitations, original reference, related research, test/reconciliation and reproduction commands. Update interview guide with specific explanation of why slower better forecasts might lose or win, without inventing results. Keep résumé wording provisional until evidence exists.

## 10. Definition of done / estimated effort

- [ ] Actual simulated arrival mechanism independently validates original no-lag behavior, causality, all accounting and timing.
- [ ] Design and candidate grid frozen before fresh seeds; all attempted outputs and conditions preserved.
- [ ] I1–I4 estimated and independently reproduced; frontier uncertainty and all placebo/sensitivity outcomes published, including failures/nulls.
- [ ] Causal distinction between observation aging, delivery delay and rank visible in paper, dashboard and README.
- [ ] Integrated repo passes clean checkout and remote CI; prior prospective freezes and original results unchanged.

Indicative 2–3 development days, not a guaranteed elapsed runtime; profile actual compute on development. Proposed 104 × 200 = 20,800 locked synthetic paths; measure runtime and memory, preserve unique runs; incremental paid compute/data budget $0. No work scheduled or started merely by drafting this PRD.

**Execution instruction:** Begin Phase 3A and 3B immediately on request. Separate commits per gate; stop before locked evaluation if causal or accounting checks fail. Complete the audited synthetic experiment and publish only after quality gates. Do not begin Phase 5, multi-asset stress, or unrelated prospective evaluations within this study. Success is a defensible conditional frontier and honest findings, not proving that speed beats information.
