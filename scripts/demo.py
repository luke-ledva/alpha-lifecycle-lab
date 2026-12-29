"""Three development fixtures independently reconciled by scalar rank and ledger logic."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from crowding.market import Scenario
from lifecycle.priority_market import simulate


def audit_trace(path):
    cash, shares, debt = path["initial_ledger"].astype(np.int64).T.copy()
    bank = path["bank"].astype(np.int64)
    prices = path["price"][:, 0].astype(np.int64)
    rank_orders = path["rank_order"].astype(np.int64)
    count = 0
    for t, x in enumerate(path["ledger"].astype(np.int64)):
        bid, bq, ask, aq, buy, sell, actual_cash, actual_shares, actual_debt, repay, bad = x.T
        rank = np.argsort(rank_orders[t])
        assert np.all(bq * (bid + (bid + 9999) // 10000) <= cash) and np.all(aq <= shares)
        assert not np.any((bq > 0) & (aq > 0) & (bid >= ask))
        candidates = set(bid[bq > 0]) | set(ask[aq > 0]) | {prices[t]}

        def objective(p, bq=bq, bid=bid, aq=aq, ask=ask, t=t):
            b = bq[bid >= p].sum()
            a = aq[ask <= p].sum()
            return (-min(a, b), abs(a - b), abs(prices[t] - p), p)

        best = min(candidates, key=objective)
        volume = -objective(best)[0]
        p = best if volume else prices[t]
        assert prices[t + 1] == p
        for limits, demand, fills, side in [(bid, bq, buy, 1), (ask, aq, sell, -1)]:
            left = volume
            expected = np.zeros_like(demand)
            for k in sorted(range(len(demand)), key=lambda j: (-side * limits[j], rank[j])):
                if side * limits[k] >= side * p:
                    expected[k] = min(left, demand[k])
                    left -= expected[k]
            assert np.array_equal(expected, fills)
        assert buy.sum() == sell.sum() == volume
        assert not np.any((buy > 0) & (sell > 0))
        fee = (buy + sell) * ((p + 9999) // 10000)
        cash += (sell - buy) * p - fee - repay
        shares += buy - sell
        debt -= repay + bad
        assert np.array_equal(cash, actual_cash) and np.array_equal(shares, actual_shares)
        assert np.array_equal(debt, actual_debt)
        assert np.array_equal(bank[t + 1], bank[t] + [repay.sum(), -repay.sum() - bad.sum(), fee.sum()])
        assert min(cash.min(), shares.min(), debt.min()) >= 0
        count += int((buy > 0).sum() + (sell > 0).sum())
    return {"auctions": len(rank_orders), "filled_order_sides": count}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("results/demo"))
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    checks = {}
    for mode in ("first", "last", "random"):
        _, trace, _ = simulate(Scenario("demo", adoption=1), [1000], priority=mode, trace=True)
        checks[mode] = audit_trace(trace)
        np.savez_compressed(a.out / f"{mode}.npz", **trace)
    (a.out / "summary.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(checks)


if __name__ == "__main__":
    main()
