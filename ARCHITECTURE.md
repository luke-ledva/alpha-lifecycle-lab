# Architecture
The integration repository is independent; source repositories remain unchanged.
- src/crowding: unchanged MIT reference auction, ledger and policy engine.
- src/lifecycle: versioned rank wrapper, augmented state/metric engine and study runner; economic IDs are invariant. Rank only reorders the submitted arrays at the matching boundary; inverse-map fills to economic IDs.
- studies/P1_priority: exact design, registered contrasts, results and audit.
- configs: explicit study and split parameters.
- results: public synthetic outcomes and versioned provenance; local dev/validation under ignored data.
- scripts: offline fixture and independent result reconciliation, figures.
- Later adapters consume only approved tracked aggregates, validate manifest and evidence labels; do not pool incompatible evidence or clocks.
