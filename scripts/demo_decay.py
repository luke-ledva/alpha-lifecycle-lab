"""Development-only D1 timing fixture; independent scalar price/ledger verification."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from demo import audit_trace

from crowding.market import Scenario
from lifecycle.decay_market import simulate


def scalar_markout(trace, horizon):
    price = trace["price"][:, 0]
    sig = trace["used_signal"][:, 0, 0]
    return float(sum(np.sign(sig[t]) * np.log(price[t + horizon] / price[t]) * 10000 for t in range(50, 319)) / 269)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("data/demo_decay"))
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    out = {}
    traces = []
    for lag in [0, 4]:
        _, trace, _ = simulate(Scenario("demo", adoption=1), [2000], delay=lag, trace=True)
        check = audit_trace(trace)
        out[str(lag)] = {**check, "hold16": scalar_markout(trace, 16), "deadline16": scalar_markout(trace, 16 - lag)}
        np.savez_compressed(a.out / f"lag{lag}.npz", **trace)
        traces.append(trace)
    assert np.array_equal(traces[0]["fundamental"], traces[1]["fundamental"])
    assert np.array_equal(traces[0]["fresh_signal"][:-4], traces[1]["used_signal"][4:])
    (a.out / "summary.json").write_text(json.dumps(out, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main()
