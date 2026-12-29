# Alpha Lifecycle Lab

**When everyone trades the same signal, who actually captures the return?**

A research program connecting information, crowding, execution and adaptive risk-taking. Phase 1 tests the role of same-price allocation in an endogenous artificial market. The results concern **synthetic mechanisms**, not empirical or tradeable alpha.

> In 3,600 fresh paired synthetic paths, the high-versus-low crowding effect was 24.39 percentage points larger for a first-ranked focal trader than under exchangeable randomized rank (95% paired interval 22.73–26.08 pp). Moving the focal to last produced a 27.11 pp interaction. Mean informed-cohort excess under random rank did not show a clear high-low gain (0.14 pp, CI −0.33 to 0.60).

![Priority and crowding](reports/figures/priority_interaction.png)

This resolves an important *model-specific* limitation in the earlier [Alpha Crowding Simulator](https://github.com/luke-ledva/alpha-crowding-simulator): the favorable focal effect is strongly contingent on the registered tie policy. It does not show real execution speed causes those returns, nor an actual strategy's profitability. At random rank there is still higher signed execution shortfall. All original results preserved.

## Lifecycle roadmap

| Stage | Status | Evidence |
|---|---|---|
| Phase 0 inventory and registration | complete for first milestone | source lineage |
| Phase 1 Who Captures Crowded Alpha? | complete | S artificial markets |
| Phase 2 Endogenous decay | planned | S, separate replay evidence if permitted |
| Phase 3 Information vs execution | planned | S |
| Phase 4 Shared infrastructure | minimal P1 contracts, remaining adapters planned | evidence-aware |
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

Offline demo independently reconstructs exact price, allocation and account settlement in three synthetic development paths. Archived outputs include all 3,600 seed paths, 111,600 informed-account observations, full registered statistical contrasts, hashes and selected dev traces. The checker uses frozen Git blobs; clone with history, not a ZIP snapshot. A repeat of locked seed simulation is a reproducibility exercise, not new confirmation:

```bash
python scripts/run_priority.py --split locked --out data/reproduction
python scripts/verify.py --out data/reproduction
```

## Originality and engineering
Reference code from author's MIT Alpha Crowding Simulator is vendored unchanged with attribution. The new contribution is the controlled rank intervention, agent distribution, paired design and evidence contract. Periodic integer uniform-price auction; finite resources; economic IDs invariant, permutation only at matching boundary. Independent design, code and numerical reviews. AI-assisted development, documented assumptions. See [related work](RELATED_WORK.md), [data contract](DATA_CONTRACT.md), and [notice](NOTICE.md). MIT for original code; dependencies under their own licenses.
