"""Priority intervention: economics stay in ID order, rank only at clearing."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from crowding.auction import Clearing, IntArray, clear


def rank_orders(seeds: list[int], steps: int, n: int, mode: str) -> IntArray:
    """Permutation [tick, path, rank] -> economic ID. Independent channel 61."""
    if mode == "first":
        return np.broadcast_to(np.arange(n, dtype=np.int64), (steps, len(seeds), n))
    if mode == "last":
        return np.broadcast_to(np.r_[np.arange(1, n), 0].astype(np.int64), (steps, len(seeds), n))
    if mode != "random":
        raise ValueError("unknown priority")
    return np.stack(
        [
            np.argsort(
                np.random.default_rng(np.random.SeedSequence([seed, 61])).random((steps, n)), axis=1, kind="stable"
            ).astype(np.int64)
            for seed in seeds
        ],
        axis=1,
    )


def ranked_clear(prev: IntArray, bid: IntArray, bq: IntArray, ask: IntArray, aq: IntArray, order: IntArray) -> Clearing:
    """Reorder exchange inputs, then return fills in economic account order."""
    if order.shape != bid.shape:
        raise ValueError("priority shape mismatch")
    if not np.array_equal(np.sort(order, axis=1), np.broadcast_to(np.arange(bid.shape[1]), bid.shape)):
        raise ValueError("invalid priority permutation")
    if np.array_equal(order, np.broadcast_to(np.arange(bid.shape[1]), bid.shape)):
        return clear(prev, bid, bq, ask, aq)
    b, bqty, a, aqty = (np.take_along_axis(x, order, axis=1) for x in (bid, bq, ask, aq))
    result = clear(prev, b, bqty, a, aqty)
    buy = np.zeros_like(bq)
    sell = np.zeros_like(aq)
    np.put_along_axis(buy, order, result.buys, axis=1)
    np.put_along_axis(sell, order, result.sells, axis=1)
    return Clearing(result.price, result.volume, buy, sell, result.imbalance)


def tied_sides(limit: IntArray, eligible: NDArray[np.bool_]) -> NDArray[np.bool_]:
    """Eligible positive-size order with another eligible same-side same-price order."""
    keys = np.where(eligible, limit, 0)
    order = np.argsort(keys, axis=1, kind="stable")
    ordered = np.take_along_axis(keys, order, axis=1)
    eq = (ordered[:, 1:] == ordered[:, :-1]) & (ordered[:, 1:] > 0)
    ties = np.zeros_like(ordered, dtype=bool)
    ties[:, 1:] |= eq
    ties[:, :-1] |= eq
    out = np.zeros_like(ties)
    np.put_along_axis(out, order, ties, axis=1)
    return out
