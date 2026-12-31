"""Scalar decision, immutable-delivery, reservation and settlement fixture."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np

from crowding.market import Scenario
from demo import audit_trace
from lifecycle.information_market import simulate


def audit_delivery(p, delay):
    events = {}
    for tick, row in enumerate(p["messages"]):
        mark = int(p["price"][tick, 0])
        cash, shares, _ = p["initial_ledger"][0] if tick == 0 else p["ledger"][tick - 1, 0, 6:9]
        score = 2 * p["observation"][tick]
        target = round(np.clip(0.5 + 20 * score, 0.05, 0.95) * (cash + shares * mark) / mark)
        qty = int(np.clip(target - shares, -20, 20))
        limit = mark * np.exp(np.clip(score, -20, 20))
        expected = (int(np.floor(limit)), max(qty, 0), int(np.ceil(limit)), max(-qty, 0), mark)
        assert tuple(row) == expected
        events[tick + delay] = expected
        delivered = events.pop(tick, None)
        assert p["arrival_id"][tick] == (tick - delay if delivered is not None else -1)
        ledger = p["ledger"][tick, 0]
        if delivered is None:
            assert not np.any(ledger[[1, 3, 4, 5]])
        else:
            assert tuple(p["arrived"][tick]) == delivered
            bid, bq, ask, aq, decision_mark = delivered
            bq = min(bq, int(cash) // max(1, bid + (bid + 9999) // 10000)) if 100 <= bid <= 1000000 else 0
            aq = min(aq, int(shares)) if 100 <= ask <= 1000000 else 0
            assert tuple(ledger[:4]) == (bid, bq, ask, aq)
            signed = ledger[4] - ledger[5]
            assert p["latency_cost"][tick] + p["arrival_cost"][tick] == signed * (
                p["price"][tick + 1, 0] - decision_mark
            )
    assert len(events) == delay
    return audit_trace(p) | {"pending_messages": len(events)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for d in (0, 2, 4):
        _, p, _ = simulate(
            Scenario("I1 demo", adoption=1), [3000], priority="random", noise_scale=0.5, delay=d, trace=True
        )
        summary[str(d)] = audit_delivery(p, d)
        np.savez_compressed(a.out / f"delay{d}.npz", **p)
        lineage = [
            dict(decision=t, scheduled=t + d, observation_sha256=hashlib.sha256(struct.pack("<d", x)).hexdigest())
            for t, x in enumerate(p["observation"])
        ]
        (a.out / f"delay{d}_lineage.json").write_text(json.dumps(lineage, indent=2) + "\n")
    (a.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)


if __name__ == "__main__":
    main()
