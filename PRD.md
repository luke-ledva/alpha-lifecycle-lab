# ALPHA LIFECYCLE LAB
## Master Product & Research Requirements Document
**Owner:** Luke Ledva | **Version:** 1.0 | **Date:** December 28, 2026  
**Status:** Proposed execution specification; each new experiment requires a separately frozen design before evaluation.  
**Repository:** proposed `alpha-lifecycle-lab` (new integration and research repository; existing repositories retained).

---

## 1. BLUF

Build a reproducible, modular research program around one question:

> How is predictive information discovered, how does competition erode or redistribute its value, how much survives execution, and how can an adaptive decision-maker respond?

The objective is **not** a live trading system, a black-box stock predictor, a platform that promises alpha, or a collection of dashboards. The objective is an integrated research environment capable of answering falsifiable questions about information, competition, friction and allocation, with honest negative findings.

The first milestone is urgent and narrow: determine whether the previously observed improvement in focal excess return under crowding is materially dependent on first-in-line execution priority. The second milestone separates natural information aging from competitive price adjustment. Subsequent milestones measure information-versus-speed tradeoffs and adaptive policies. Integration proceeds once each mechanism is credible; the platform must not become an engineering exercise detached from research.

**Target audience:** quantitative trading and research interviewers, technically sophisticated investors, a skeptical independent reviewer, and the portfolio owner. Demonstrate systems engineering, stochastic modeling, rigorous counterfactuals, numerical validation, and financial interpretation.

### Success is not a particular sign or p-value

A well-audited null, reversal, failed benchmark or inconclusive estimate is a successful research deliverable if it genuinely answers the registered question. No desired result may be encoded into the model; no selection of a winning model based on locked outcomes; no invented empirical validation.

## 2. Existing work and integration boundaries

The following local repositories were inspected by name or design document when drafting this PRD. Commit references are inventory snapshots, not a claim about all upstream repos or current remote CI status. At execution, recheck actual HEAD, branches, working tree, README/design and provenance before any reuse.

| Repository / module | Observed local reference | Contribution | Scientific boundary |
|---|---|---|---|
| alpha-crowding-simulator | a17e936 | Endogenous 60-agent periodic call auction; signal correlation, finite resources, liquidity, credit, stress | Synthetic; focal ID0 tie priority; H5 endpoints duplicate H1 in reverse; no actual market timing |
| order-book-alpha-research | 08abe5e | A11/A12 touch execution, A13 Half-Life of Alpha | A13 development tape already seen; receipt-clock quote lookup is not measured network latency; no endogenous price impact |
| adaptive-market-making | 8eb5112 | Validated synthetic market-making benchmarks, adaptive controllers, E3 exposure-matched empirical replay | E3 development comparison is exploratory; scheduled prospective run separate |
| portfolio-risk-engine | eb79212 | Walk-forward capital allocation, covariance estimation, exposure/cost-fair benchmarks | Monthly industry returns; not intraday trading data |
| market-making-simulator | a23deca | Analytic Avellaneda–Stoikov / GLFT reference validation | Stylized assumptions, not interchangeable with call auction |
| volatility-risk-premium | 979550f | Tail-risk and short-volatility regime research | Historical option economics; not direct calibration of artificial multi-asset shocks |
| defense-procurement-alpha | d2c42f7 | Alternative-data research, recorded provenance and lag sensitivity | Historical USAspending current records not point-in-time; spent holdout not fresh evidence |
| earnings-alpha-research | verify from existing portfolio directory | Filing-aware fundamental prediction and research workflow | Verify access, permissions and point-in-time semantics; do not recreate or fetch blocked SEC data |

The realized crowding result motivates Phase 1: at full relative to zero adoption, focal excess was +25.55 percentage points (95% paired interval 23.62–27.65) in a 6,000-path locked artificial market. Signed execution shortfall rose; the leverage interaction was inconclusive. The independent audit noted same-price priority for focal ID 0 and exact endpoint dependence between H1 and H5. That is *a model-specific unresolved mechanism*, not evidence of tradable alpha or a diagnosis of real exchange behavior. Phase 1 must not assume priority explains the entire result.

### Hard protection rules

- Do not edit existing frozen designs, evaluate spent holdouts as new confirmation, move active recorder files, modify schedules, interrupt collection or access prospective A12/E3 windows. Existing scheduled A12 on Dec. 31 and E3 on Jan. 1 remain independent. Verify their actual status; dates are planned evaluations, not proof of completion.
- Use read-only metadata and committed public artifacts for adapter development. If source reliability or permissions are uncertain, report a blocker. Never probe alternate headers/credentials against blocked endpoints.
- New research uses new namespaces, new random seeds and new immutable output directories. Preserve original runs, including failed gates, and document amendments. No post-result replacement of a primary estimand.
- Treat the original crowding locked results as motivation only. Reproduce archived fixture calculations as regression checks without calling this a new holdout. New seeds yield independent Monte Carlo draws conditional on the same model, not empirical replication.
- Existing market data stays local under source-specific licenses. Public outputs only include permitted aggregate or fully synthetic artifacts and manifests; no raw recorded feed, SEC/USAspending bulk or third-party datasets committed.
- No paid services, new external data purchases, real orders, brokerage connections, credentials in code, fund deployment or live signals. Local CPU within approved resource limits only.

## 3. Product vision and user experience

The research platform is a thin orchestrator and evidence browser. Each study retains its native model and units, with a common provenance and evaluation layer. Users can browse the lifecycle from signal measurement through cost, competition and adaptation; inspect hypotheses, controls, artifacts and limitations; reproduce an offline synthetic fixture; and compare **compatible** experiment cells.

### User stories

1. Reviewer: see what was frozen, what changed, exactly which outputs support a claim, and whether an independent reviewer verified it.
2. Researcher: run a small deterministic fixture, extend a model with a new study, and evaluate a predeclared contrast without tuning on locked data.
3. Interviewer: see one coherent research story, inspect equations and results, and reproduce an important finding in minutes.
4. Portfolio owner: know what has finished, what needs verification, what is genuinely differentiated, and what can accurately be described on a résumé.

### Non-goals

No central monolithic replacement of all repositories. No cross-market universal Sharpe ranking. No combined equity/crypto/option cash P&L, universal alpha half-life, or causal extrapolation from replay into an endogenous world. No claim of novel foundational theory without thorough literature comparison. No neural network merely for prestige. No latency claims in milliseconds for uncalibrated simulated auction ticks.

## 4. Shared mathematical framework and evidence labels

Let I_t be information available at the decision time, F_t a latent value where one exists, P_t the observable mark, s_t a predictable signal, a_t the decision, f_t actual modeled fills, q_t holdings, C_t cash, D_t debt and E_t marked equity. Define decision time, arrival time, execution time and valuation time separately. Use signed quantities and explicit units.

- Statistical value: conditional signed markout on a prespecified common cohort and horizon, per signal opportunity. Mid-price prediction is not executable P&L.
- Economic value: gross modeled fills-to-exit exposure result minus explicit fees and costs, with inventory marked and nonfills retained; do not double subtract arrival shortfall already embedded in execution price.
- Competition effect: paired counterfactual difference when other traders' information/capital/priority changes, holding exogenous streams and designated controls fixed.
- Capacity: a specified threshold crossing in an observed treatment grid, with uncertainty; if not observed, undefined/censored, never extrapolate dollars.
- Adaptation value: paired improvement over equally constrained static and state-independent participation/exposure-matched controls, net of policy turnover/cost and with tail-risk measured.
- Half-response/decay: first measured horizon reaching half a positive reference under a predefined sign/censoring convention. Different horizons and universes are different estimands. If reference is nonpositive, undefined. Never fit an exponential solely to force a half-life.

Evidence levels (never silently upgrade):
- **S**: synthetic mechanism conditional on modeled assumptions.
- **D**: previously observed historical/replay development; exploratory.
- **H**: genuinely unspent historical chronological test, only if documented in its original research.
- **P**: prospectively frozen and completed observation window with passed data gate.
- **U**: blocked, invalid, undefined or not evaluated.

Every plot/table and claim carries the evidence label, native units, denominator, sample, uncertainty scope and limitations. P is not proof of actual fill or market impact; S and D cannot validate one another as empirical causal studies.

## 5. Phase 0 — research inventory, contract and freeze

### Deliverables

- `PORTFOLIO_MAP.md`: per-repo commit, license, dataset lineage, output/evidence status, open findings, existing prospective freezes, supported adapter scope.
- `RELATED_WORK.md`: verify primary references with publication DOI/link and accurately characterize existing simulation and quant projects. Starting points from crowding/A13/E3 include Khandani–Lo, Brunnermeier–Pedersen, Brock–Hommes, ABIDES, HftBacktest, Cont–Kukanov–Stoikov, Gould–Bonart, Aquilina–Budish–O'Neill and GLFT. Search actual execution priority/queue economics, latency arms races, signal decay, and adaptive allocation literature and GitHub projects. No assertion of uniqueness from a superficial search; compare research design, mechanics, verification and boundaries.
- `ARCHITECTURE.md`, `DATA_CONTRACT.md`, `RESEARCH_REGISTRY.json`, `LICENSE`, `NOTICE.md` and minimum deterministic fixture.
- For each subsequent study: `studies/<id>/DESIGN.md`, machine-readable config and immutable candidate manifest, independent design review, pre-lock gate, hashes and stage commit.

### Stop condition

If there is a material unresolved defect in baseline execution/ledger, unknown licensing, or inability to preserve original policy semantics, freeze the affected adapter and complete other independent work. Do not change the baseline to make the new analysis easier. Reproduce public summary contrasts from archived files; confirm original crowding fixture and locked input hashes. Verify A12/E3 freeze files unchanged before and after work by comparing metadata/hash only, without opening their windows.

## 6. Phase 1 — Who Captures Crowded Alpha? (flagship, build first)

### Question

Does queue/tie allocation explain part of the apparent benefit of forecast synchronization for one trader? How are gains/losses distributed across otherwise comparable informed accounts?

### Design

Extend the original crowding simulator in a separately versioned engine/adapter; use original agent rules, endowments, fee convention, fundamental process and credit logic as a reference. Preserve economic identity and independently keyed exogenous draws when permuting order priority. Do **not** permute RNG agent identifiers, resource assignment, information structure, or strategy role. No queue time in a periodic call auction unless explicitly modeled. All same-price allocation regimes must conserve fills/account cash and shares.

Minimum factorial: adoption fractions 0, .5, 1; priority regime fixed focal-first (original reference), fixed focal-last (swap economic rank only), and keyed randomized same-price rank (uniform permutation per auction across all IDs, independent of demand/outcomes). Consider a fourth rotating-rank or pro-rata rule only if registered and implemented consistently; pro-rata integer residual allocation must be unbiased or transparently defined. Do not call these actual exchange price-time rules. For a fixed agent priority comparison, preserve order of all nonfocal agents relative to one another. Primary experiment unlevered at original dealer depth; a secondary dealer-depth factorial if runtime permits. Focal signal remains common at all adoption; other informed peers retain original assignment. Include original adoption endpoint as a reference with new seeds.

### Outcomes

Measure each active investor net marked excess relative to its own fixed benchmark as in original study; total and average cohort net excess explicitly weighted by fixed initial (or warmup, predeclare which) equity. Cohort includes focal and all 30 eligible agents; separately report the 30 peers and common vs diverse subgroups where nonempty. Report cross-agent distribution, peer mean, focal-minus-peer difference, extreme quantiles, fill rate by order price/rank, tied order opportunities, filled and unfilled quantity, signed shortfall, total paid fees, wealth transfers, market volume, inventory and price dispersion. Capital-weighted averages and unweighted per-account averages are not interchangeable. Reconcile any expanded trace and all denominators with the engine ledger.

Primary contrast P1: paired difference-in-differences in focal excess return, high minus low adoption under focal-first minus high minus low adoption under randomized priority. H0 no interaction, directional economic expectation positive; inference two-sided. A large difference indicates the **registered priority policy intervention** changes the measured synchronization effect, not solely a post hoc theory about priority; the changed fills can alter future prices and decisions.

Secondary P2: focal-first vs focal-last interaction; P3: high-low average informed-cohort excess under randomized rank; P4: high-low change in focal-minus-peer gap under randomized rank; P5: high-low signed execution shortfall per warmup equity under randomized rank. Report tie-opportunity-level allocations as mechanism diagnostics, not independent observations. Family Holm correction on P2–P5; no separate claim for duplicated algebraic endpoints. Report priority × liquidity descriptive.

### Acceptance

- Oracle scalar fixture reconstructs clearing prices, equal-price allocation, reservations, no-self-trades, partial fills, no-trade, credit, fees, defaults. Focal identity swap with economic rank fixed does not alter quotes at identical state (RNG role mapping test).
- Reference mode reproduces original fixture exactly or a predeclared strict tolerance for floating metrics; integer settlement exact. Random ordering is deterministic given seed and independent of outcomes; many equal-price identical orders show exchangeable allocation across random seeds.
- Fixed common information/returns independent of ordering; trace proves causal timing and verifies full market feedback, not an exogenous imposed P&L change.
- New seeded dev/pilot and validation only, separate from original 0–299. Start proposed ranges 1000–1049 dev, 1050–1099 validation, 1100–1299 locked. Finalize count/grid based on compute and precision before any locked outcomes; if larger, predeclare. Never adapt sample to significance. Report path-level paired bootstrap (5,000 draws) and effect sizes/MCSE; inference unit = seed.
- Report exact original and new estimates side-by-side with appropriate caveats; all hypotheses including nulls. If priority does not materially explain original sign, say so. No new headline claim until independent review.

**Output:** `studies/P1_priority/` paper, audit, reproducible CSVs, effect/interaction charts and cross-agent distribution. This milestone alone should produce a valuable upgrade, not depend on remaining phases.

## 7. Phase 2 — Endogenous Alpha Decay: information aging vs competition

### Core question

How do delayed decisions and changing information persistence interact with competitive repricing? Can we separate statistical opportunity from execution and inventory effects in the model?

Two distinct branches:
1. **S (endogenous):** extend the validated call auction. Vary latent persistence and observation/arrival delay relative to the synthetic clock.
2. **D/P (replay):** ingest A13's public aggregate development result, with its own fixed deadline/hold definitions. Only after existing A12/E3 independently finish may a separate fresh tape window be proposed. If not genuinely unspent, report D or blocked. Never compare simulated ticks numerically to milliseconds without empirical calibration.

### Experimental design

Predeclare matched horizon H and delays d (e.g. ticks 0,1,2,4,8,16; fixed deadline feasible d < H; H in {8,16,32}); persistence phi in {.2,.5,.8,.95}; adoption in {0,.5,1}; priority exchangeable. To separate persistence from variance, set innovation standard deviation proportional to sqrt(1-phi^2) to maintain fixed stationary state variance, initialize appropriately or allow burn-in; clarify this also changes future cumulative drift variance. Use same standard-normal streams across treatments. Keep forecast noise variance and marginal standardized signal quality controlled where possible; disclose what varies. Delay intervention must be causal:

- Signal aging: hold decision time fixed and replace current information with stale observation, retain current permitted account/market state. No use of future information.
- Arrival delay: submit an instruction formed earlier, execute only at scheduled future auction; independently define which orders remain outstanding, cancel/replace rules, cash/share reservation, stale quotes and event order. If this stateful queue cannot be validated, do not use arrival-delay claims; deliver aging branch only.
- Fixed deadline and fixed post-arrival hold both measured, not conflated. Keep signal cohorts/eligibility invariant across compared delays or declare paired common subset and missing counts. To avoid assigning a causal price response to pure stale quotes, record probe markouts and separate actually executed fills; fully endogenous policy effects require the engine to rerun same-seed treatments.

Primary D1: difference in normalized expected signed markout retention at d=4, H=16 fixed hold, p=1 vs p=0, phi=.8, using additive contrasts if reference mean near zero/nonpositive. Freeze exact definition including markout denominator and use a fixed-scale absolute paired difference as primary, ratio and half-life descriptive only. Secondary D2: persistence × aging interaction, D3: delay × adoption effect on cumulative net excess / original opportunities, D4: fixed deadline vs fixed hold difference in retention; Holm family with exact predeclared endpoints. Separate no-information placebo (signal latent component removed). No future-label gating of decision streams. Pulse response is not equivalent to alpha half-life.

### Research outputs

Plot statistical markout vs economic outcomes on native clocks; paired uncertainty over seeds, half-life brackets/censoring, coverage/fills, fees, risk, and effect interactions. Account for overlap of markout horizons (seed-level inference for synthetic). Real replay inference uses predeclared independent episode/day blocks, not individual overlapping decisions. Use aggregate A13 to illustrate methodological differences, not empirical validation of simulated causality.

## 8. Phase 3 — Information vs Execution Advantage

### Question

Under constrained liquidity, what tradeoff exists between informational precision, observation/arrival delay and priority? Does faster execution substitute for a more accurate signal in this model?

Use Phase 1 and Phase 2 independently validated primitives. Keep unlevered wealth, risk caps, policy mapping, fees, resource supply and background agents matched. Select an exchangeable-priority reference rather than silently restore focal-first advantage.

Proposed design: pair focal probes with distinct, preassigned signal noise scales (.5x, 1x, 1.5x, 2x baseline), lags (0,1,2,4 validated simulated ticks), and adoption (0,.5,1), dealer quantity cap (4,12); symmetric economic IDs and matched random streams. Noise scale is a modeled input, not actual forecasting accuracy. Report realized RMSE to defined latent target, directional accuracy, forecast correlation and marginal calibration. If using two probes simultaneously, both affect the market; compare paired separate economies or explicitly distinguish competing-probe equilibrium. Do not reuse outcomes to select the benchmark.

Primary I1: fixed paired low-quality/faster vs high-quality/slower comparison, e.g. noise 1.5x, lag0 vs .5x, lag2 at high adoption and default liquidity. Secondary I2: accuracy × delay interaction, I3: liquidity moderation, I4: priority moderation. Freeze final factorial and contrasts after a non-locked feasibility pilot. All results displayed; no optimization over locked paths.

Frontier definition: for each measured delay and regime, show candidate precision levels whose confidence interval for the paired net-excess comparison vs a fixed reference is distinctly positive, crosses zero, or negative. Also show possible nonmonotonicity and indeterminate regions; a crossing between discrete tested levels is a bracket, not a continuous optimal latency or break-even estimate. No suggestion to pay for real technology, no conversion to dollars/production latency. Report mean, tail risk and P&L distribution, not a single maximizer.

## 9. Phase 4 — Shared Research Infrastructure (thin, evidence-first)

Implement only generic contracts that demonstrably reduce duplication. Do not migrate legacy engines into one implementation or depend on private paths. Prefer small pure adapters consuming explicit manifest versions and existing output schemas, using `git -C <repo> show`/tracked snapshots and explicit CLI repo locations.

Proposed layout:

    alpha-lifecycle-lab/
      README.md  PRD.md  PORTFOLIO_MAP.md  ARCHITECTURE.md
      DATA_CONTRACT.md  RELATED_WORK.md  AUDIT.md  NOTICE.md
      configs/
      src/lifecycle/{contracts,registry,provenance,metrics,paired,adapters}/
      studies/{P1_priority,D1_decay,I1_information,A1_adaptation,S1_stress}/
      scripts/{demo,verify,run_study,build_report}/
      results/{manifests,synthetic_fixtures,aggregate}/
      dashboard/
      reports/
      tests/  .github/workflows/  Makefile  pyproject.toml  requirements-lock.txt

### Versioned contracts

1. Run manifest: study/version, evidence, engine commit/config/code hash, parent data fingerprint and allowed date range, seed set/split, timestamp convention, units, native venue/instrument/model, parameters, licenses, quality gate, omitted count/reason, runtime/memory/software, amendments, status, output hashes.
2. Opportunity observation: stable ID (seed/episode/market/instrument/event), observed_at and decision_at, eligible, direction, forecast and target definition, market data age, horizon/deadline, precision/latency units and evidence tag. Timezone-aware UTC for actual timestamps; integer synthetic tick for simulation. Never compare the two as same unit.
3. Order/fill: requested, submitted, filled, canceled/nonfill reason, prices, actual modeled execution timestamp or tick, side, shares/quantity, tick, fee currency, arrival reference, instrument, passive/aggressive if meaningful; credit and terminal marks separate. No fabricated timestamp for missing timing.
4. Path or episode metrics: numerator, denominator, currency, mark convention, benchmark, net/gross, notional, risk and tail diagnostics, valid counts, uncertainty method, treatment labels and paired IDs.
5. Hypothesis artifact: contrast, estimate, CI, p and adjusted p if valid, effect units, tested family, independent sampling unit, missing/undefined reasons, evidence tag, source path/hash and signed direction.
6. Cross-study display: comparisons require same estimand/clock/units/benchmark and explicitly compatible lineage. Schema rejects illegal joins, annualization or aggregation by default.

### Quality gates

- Unit conversion and sign tests; paired sample completeness; synthetic/empirical evidence mixing raises explicit exception unless descriptive side-by-side view labels both; no adapter opens raw data by default. Unknown required fields fail, optional missing fields display unknown.
- Verify archived output hashes and metrics independently of each runner. One command offline demo under 60s measured on local machine, smoke separate from main study. Exact dependency pins (including dashboard transitives where compatibility observed), lint, type checks, clean clone CI, test actual dashboard controls. No dependence on machine-specific absolute paths.
- Public GitHub release only after license and private-data checks, independent review of promoted claims and passing CI. Preserve commit history, no force-push; if approved credentials fail, diagnose standard Git auth/transport, never workaround access control. Use existing approved publication scope for these research repos. Record any blockers.

## 10. Phase 5 — Adaptive Strategy Deployment and Capital Allocation

### Main research question

Can a bounded adaptive controller respond to changing signal quality, liquidity and competitive pressure more effectively than an equally exposed static policy?

This is a controls problem, not a hunt for the best historical returns. Reuse mathematical insights from adaptive-market-making and risk-engine design, but independently register model and policy interfaces. Do not compare GLFT CE to a different risk functional or use an empirical return series to calibrate an artificial quote arrival model without documented mapping.

### Environment

Construct causally generated regime sequences affecting latent informativeness/noise, persistence, eligible synchronized capital or dealer liquidity (separate each initially). Hidden regimes not disclosed to deployable controller. Explicit observation process uses only past realized forecast errors/markouts when labels mature, observable depth, spread/auction indicators, filled volume and inventory. Define reset boundaries and sequential estimation with bounded parameters, sample minimums and shrinkage to training priors; missing/zero-volume cases must be safe. Do not give true regime state, future labels, ex post P&L or competing agents' private forecasts to adaptive policy.

### Policies

- B0 no trade/cash or fixed benchmark as appropriate; B1 static risk-capped baseline.
- B2 static rebalanced with same risk/turnover caps, and state-independent participation control matched on exposure using development only.
- B3 rolling window forecast quality and liquidity gating, fixed predeclared rules.
- B4 causal change detection + bounded target risk allocation with shrinkage, turnover budget and cooldown. Tune only on development, exposure/preregistered objective; freeze parameters and selection log before evaluation.
- B5 oracle with true current regime (clearly labeled unattainable upper reference; not clairvoyant future innovations).
- Ablate information decay, liquidity sensing, change detection, and transaction-cost adjustment separately with shared random paths. Match risk budget and capital at initialization; report realized mismatch and use predeclared feasibility tolerance for static participation/exposure controls. If unmatched, state so rather than attributing exposure reduction to timing skill.

### Primary and secondary tests

A1 paired difference of predeclared net certainty equivalent or normalized marked net return **with** exposure constraint, B4 vs exposure-matched static B2, on fresh seeds and locked regime generator. If using CE, use an appropriate delta/bootstrap uncertainty estimate, specify gamma and stable logsumexp; don't use mean P&L's SE for CE. A2 downside expected shortfall or drawdown; A3 turnover/cost and exposure mismatch; A4 adaptation delay/false alarms relative to regime events (true state only used after policy execution). Secondary Holm family; report stable/no-change placebo, high-noise failure, abrupt and gradual regimes; independent baseline tests/no free liquidity. No annualization of artificial ticks.

Confirmatory evaluation can be S only until a separate prospective protocol has genuinely independent data and the execution model/permissions justify its claims. If moving into real replay, match participation-based risk controls and carry over synthetic policy only through predeclared observable mapping; no interpretation of fictional fills as executable. Existing E3 provides methodological motivation, not a new tuning/confirmation pool.

## 11. Phase 6 — Optional Multi-Asset Funding Contagion

Only initiate after single-asset margin logic and priority results pass audit. Model at least three artificial assets with independent/common fundamental factors and explicitly fixed cross-asset cash resources; funds have overlapping portfolio holdings and leverage limits. Risk and margin checked on aggregate balance sheets, liquidation policy predetermined (pro rata vs liquidity-first), no cross-asset cash creation. Clearing can be synchronous with pre-reserved resources or fixed ordering; disclose ordering advantage and test permutations. Forced sales executed only against real modeled demand, no forced mark shifts, no infinite lender.

Plausible experiment: shock one asset only; vary overlap of eligible portfolios at fixed gross exposures, leverage, and dealer depth. Use matched exogenous factors. Primary S1 difference in **unshocked assets' excess price drawdown relative to matched no-shock world** under high vs low overlap at fixed leverage; secondary shock × leverage × overlap interaction, default, actual matched forced sales, lender writeoff, unfilled liabilities, recovery censoring. Control no leverage, no overlap and factor correlation; prove latent unshocked assets receive no direct shock. Ledger reconciliation across all assets and funding pools. Conditional synthetic systemic stress, not a prediction of real crises. Volatility-risk-premium and risk-engine evidence shown adjacent only if legally and scientifically compatible.

## 12. Research discipline: common rules

- Three stages *per experiment*: exploratory dev; validation for invariants/benchmark sanity and prespecified numerical convergence, not desired effect; locked fresh seeds or prospective tape. Disjoint seeds across phases (suggest 1000-, 2000-, 3000-, 5000-, 6000-series namespaces with explicit freeze). Both within-study paired seeds and independent stage seeds.
- One primary endpoint/family per flagship study; exact direction, contrast, scale, null, sample count, interval method, resampling unit, missingness handling and multiplicity before locked outcomes. Use effect size + uncertainty; paired/cluster bootstrap retaining repeated draws. Power/precision planning from blinded or dev data. Do not stop early on significance or add seeds after viewing locked outcomes.
- Log every evaluated cell and every attempted run, including failures. Retain nulls, bankruptcy, no-fills, missing recovery. No outcome-selective filtering. For missing valuations, suppress affected economic result where appropriate rather than silently drop failed paths. Explicit definition/denominator.
- Common random numbers: independent exogenous draws keyed by seed, channel, tick and **economic** identity; random priority separate independent stream. Paired seed/episode inference. Never treat agents, orders, overlapping returns or bootstrap replicates as independent markets.
- Statistical intervals characterize uncertainty of specified model/data, not uncertainty of all model assumptions. Use independence where justified; independent seed paths vs contiguous time blocks, not arbitrary iid trades. For short samples, label exploratory and limited precision.
- Profiles before optimization, clean reference implementation, precision and discretization convergence checks where applicable, cross-platform regression tolerances registered prospectively. Any bug changing outcomes: freeze first outputs, write amendment, rerun development first, independent disposition; if locked rerun needed, disclose spent holdout and preserve original/corrected results, no retuning. Fresh confirmatory test only on new data/seeds.
- Reviewers explicitly independent of result preferences. With existing user authorization, delegate design, code/accounting and post-run numerical reviews to separate agents where available; reviewer may not modify primary or inspect locked outputs before freeze. Document if independent review unavailable; block elevated claims. If an automation is scheduled, state exact window and prerequisites; don't promise background execution that is not running.

## 13. Dashboard and portfolio packaging

### MVP

Provide a local offline Streamlit or equivalent research dashboard with:
- Lifecycle map and source project links.
- Filters by study, evidence class, model, experiment cell, and statistic; sources and denominators visible.
- Priority: focal vs peer distributions, interaction effects, tied orders/underfills and clearing example.
- Decay: matched statistical/economic curves, sampling horizon, censoring and separate clock labels.
- Information vs execution: measured grid and uncertainty classification; unknown regions visibly unknown.
- Adaptation: static/matched/oracle comparison, net P&L and tail metrics, exposure, turnover and change detection diagnostics.
- Results table: predeclared comparison, point estimate, 95% interval, p-adjustment/status, model limitations, link to specific audit/manifest; no ranking by flattering outcomes.
- Evidence-tag controls and explicit aggregate input files; offline reproducible demo with no network. Native results and development/locked outputs distinguished. No fabricated UI data presented as research.

### Research deliverables

For each completed study: 6–12 page equivalent manuscript Markdown (optional PDF), mathematical foundations, data/units dictionary, design and amendment log, CSV/JSON + figure outputs, independent audit, reproducibility commands, limitations, and concise interview guide. No report is "complete" merely because code runs.

Flagship README: question, research contribution relative to known work, strongest supported and null findings, visual results, native scope/limitations, source lineage and demo. Maintain public registry of related projects rather than duplicate code/results. Resume bullets only after results exist and independent checks; distinguish AI-assisted work from personally verified understanding. Example provisional wording (no outcome invented): “Built an endogenous market laboratory to isolate execution priority, information decay and liquidity effects using paired agent-based simulations and audited cash/share accounting.” Replace only with measured scope after execution.

Portfolio goal: 3–6 strong pinned projects. Candidate narrative: Alpha Lifecycle Lab (umbrella), Adaptive Market-Making, Order-Book Execution/Half-Life, Defense Procurement Alpha, Portfolio Risk Engine. Keep crowding pin separate only if its independently useful experiment deserves it; avoid redundant pins. Prioritize explainability in an interview over project count.

## 14. Operational plan, resources and decision gates

| Milestone | Deliverables | Definition of pass | Rough effort (not measured) |
|---|---|---|---|
| 0 Inventory/protocol | registry, source boundaries, license review, design freeze, fixture | reproducible baseline, independent design approval | 2–4 hours |
| 1 Priority | new engine extension + factorial; separate paper and audit | exact allocation/ledger, fresh validated paths, credible contrasts | 1–2 development days |
| 2 Decay | separate aging/arrival, persistence and competition | causality, denominator and native-clock tests | 2–4 days |
| 3 Information/speed | registered matrix, uncertainty frontier | no cherry-pick; feasible controls | 2–3 days |
| 4 Contracts/platform | adapters, registry, local dashboard | clean checkout, schema validation, no evidence contamination | 2–4 days |
| 5 Adaptive controller | static/participation-matched/oracle, ablations | exposure match/provenance, bounded causal policy | 3–5 days |
| 6 Optional contagion | multi-asset engine, stress study | cross-asset accounting and credible no-shock controls | 3–6 days |
| Release | manuscript, demo, CI, independent audits, pin-ready presentation | no unresolved material flaws in promoted claims | 1–2 days |

Rough 11–20 development days for core phases plus optional stress; estimates subject to actual tool/time, data availability, and profiling. They are not guarantees, wall-clock promises or ongoing jobs. Execute Phase 1 first as an independently publishable milestone. Profile 10–20 development seeds and extrapolate only after measurement. Start conservative sequential batches while recorders active; no unbounded compute, avoid high load on recorder host, stop if collection health, disk space, memory or sustained CPU contention risks existing experiments. Zero incremental paid compute/data budget; energy and local storage are not free. If a run is long, use checkpoints, unique directories, logs, and monitor actual processes. No background claims without process or explicit automation. User need not micromanage routine local steps; ask only for material design conflicts, unavailable data/auth, new cost, resource contention or expansion beyond authorized scope.

### Release checklist

- [ ] Source repo inventory and exact permissible evidence verified; A12/E3 freezes protected.
- [ ] Study preregistration, registered fresh seeds/windows, negative controls and independent pre-lock review.
- [ ] All exact accounting, matching, RNG, causal timing and reference regression tests pass.
- [ ] Frozen runner commits and complete attempted/first result lineage retained.
- [ ] All primary/secondary outputs reconciled independently, no material unresolved defect in promoted conclusions.
- [ ] Important design limitations visible in README, paper, dashboard and interview guide.
- [ ] Native units/evidence labels enforced; no empirical alpha claims from synthetic study.
- [ ] Offline demo and clean clone quality gates verified, dashboard controls exercised, licenses/secret/raw data check.
- [ ] Publish approved completed repository changes, verify remote commit and CI; report any failed push or CI rather than call publication finished.

## 15. Execution instruction for coding agent

Execute this PRD incrementally in a new integration repository. Read the actual existing designs and project state before coding. Start with Phase 0 and Phase 1; do not launch all phases simultaneously or wait on A12/E3 unnecessarily. Register and commit each new study's final exact parameters before locked evaluation. Phase 4 can begin with small schema/manifest helpers for Phase 1, but defer broad dashboard infrastructure until scientific results justify it. Favor auditable original implementations and carefully attributed reuse. Do not overwrite existing results or adjust hypotheses after viewing locked output. Use the already approved independent audits, local research compute and quality-gated GitHub publishing; report measured progress and blockers. Return at each milestone with commit/remote status, tests, expected next gate, findings (including nulls) and remaining limitations.

**Final bar:** a technically credible portfolio that tells a single research story from information to implementable opportunity, with specific, reproducible experiments that could prove its hypotheses wrong.
