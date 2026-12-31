# Alpha Lifecycle Lab

**When everyone trades the same signal, who actually captures the return?**

A research program connecting information, crowding, execution and adaptive risk-taking. Phase 1 tests the role of same-price allocation in an endogenous artificial market. The results concern **synthetic mechanisms**, not empirical or tradeable alpha.

> In 3,600 fresh paired synthetic paths, the high-versus-low crowding effect was 24.39 percentage points larger for a first-ranked focal trader than under exchangeable randomized rank (95% paired interval 22.73–26.08 pp). Moving the focal to last produced a 27.11 pp interaction. Mean informed-cohort excess under random rank did not show a clear high-low gain (0.14 pp, CI −0.33 to 0.60).

![Priority and crowding](reports/figures/priority_interaction.png)

This resolves an important *model-specific* limitation in the earlier [Alpha Crowding Simulator](https://github.com/luke-ledva/alpha-crowding-simulator): the favorable focal effect is strongly contingent on the registered tie policy. It does not show real execution speed causes those returns, nor an actual strategy's profitability. At random rank there is still higher signed execution shortfall. All original results preserved.

## Phase 2: What happens when information ages?

16,800 fresh paired synthetic paths: at full adoption, four-auction stale observations reduced H16 signed markout by 17.69 bp less than at low adoption (95% interval 9.62–25.04). **Modeled focal marked excess remains negative**; shared-noise placebo can itself produce positive markout via endogenous market feedback. Not actual latency or a standalone strategy. [D1 registered results](studies/D1_decay/RESULTS.md) · [research note](reports/D1_RESEARCH_NOTE.md).

![D1 aging study](reports/figures/d1_aging.png)

The A13 order-book comparison uses only 18 previously published aggregate rows and a separate native clock; no raw tape access, no pooled inference.

## Phase 3: When does better information lose to faster execution?

**20,800 new paired synthetic paths across 104 conditions.** At full adoption and dealer cap 4, a faster/noisier profile achieved +10.57% marked excess versus −7.33% for the more precise profile delayed by two auctions: a +17.90 percentage-point paired difference (95% CI +16.21 to +19.66). Better decision accuracy did not translate into better economic outcomes in this comparison. The precision-by-delay interaction is inconclusive, and the informed cohort has negative excess under both profiles. No claim about real trading latency or profit.

![Information and delivery frontier](reports/figures/i1_frontier.png)

The new causal order clock preserves original decision limit and size, reserves only at arrival, and accounts separately for carry-in and terminal pending messages. The published frontier has 90 paired nonreference comparisons, with simultaneous model-conditional intervals. [I1 research note](reports/I1_RESEARCH_NOTE.md) · [results](studies/I1_information/RESULTS.md) · [design](studies/I1_information/DESIGN.md) · [audit](AUDIT.md). Original locked artifacts preserved; a two-column finite-count reporting defect was corrected in a separately hashed summary with no simulation rerun.

## Lifecycle roadmap

| Stage | Status | Evidence |
|---|---|---|
| Phase 0 inventory and registration | complete for first milestone | source lineage |
| Phase 1 Who Captures Crowded Alpha? | complete | S artificial markets |
| Phase 2 Endogenous decay | aging study complete | S + separate A13 development aggregates (D) |
| Phase 3 Information vs execution | complete, independently audited | S |
| Phase 4 Shared infrastructure | minimal contracts + A13 aggregate adapter; remaining adapters planned | evidence-aware |
| Phase 5 Adaptive allocation | planned | separate fresh experiments |
| Phase 6 Multi-asset stress | optional | S |

The umbrella keeps related repositories separate. See the [portfolio inventory](PORTFOLIO_MAP.md) and [master PRD](PRD.md); no prospective A12/E3 data opened or schedules modified. [P1 registered design](studies/P1_priority/DESIGN.md) · [results](studies/P1_priority/RESULTS.md) · [paper](reports/RESEARCH_PAPER.md) · [audit](AUDIT.md).

## Reproduce
Python 3.12; no market data, account keys or paid service.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install '.[dev]'
make test lint types
make demo verify
make dashboard
```

Offline demo independently reconstructs exact price, allocation and account settlement in three synthetic development paths. Archived outputs include all 3,600 P1 seed paths, 111,600 informed-account observations, 16,800 D1 paths, 20,800 I1 paths, full registered statistical contrasts, hashes and selected dev traces. The checker uses frozen Git blobs; clone with history, not a ZIP snapshot. A repeat of locked seed simulation is a reproducibility exercise, not new confirmation:

```bash
python scripts/run_priority.py --split locked --out data/reproduction
python scripts/verify.py --out data/reproduction
# I1 reproduction: simulation then separately repair summary schema
PYTHONPATH=src python scripts/run_information.py --split locked --out data/i1_reproduction
python scripts/correct_information_summary.py --source data/i1_reproduction --out data/i1_reproduction_summary
python scripts/verify_information.py --out data/i1_reproduction --corrected data/i1_reproduction_summary
```

## Originality and engineering
Reference code from author's MIT Alpha Crowding Simulator is vendored unchanged with attribution. The new contribution is the controlled rank intervention, agent distribution, paired design and evidence contract. Periodic integer uniform-price auction; finite resources; economic IDs invariant, permutation only at matching boundary. Independent design, code and numerical reviews. AI-assisted development, documented assumptions. See [related work](RELATED_WORK.md), [data contract](DATA_CONTRACT.md), and [notice](NOTICE.md). MIT for original code; dependencies under their own licenses.
