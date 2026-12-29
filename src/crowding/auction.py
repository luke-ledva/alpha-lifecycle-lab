"""Batched deterministic uniform-price call auction with integer tick settlement."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

IntArray = NDArray[np.int64]


def fee_per_share(price: IntArray) -> IntArray:
    """One bp rounded up to a whole cent per share."""
    return (price + 9999) // 10000


@dataclass(frozen=True)
class Clearing:
    price: IntArray
    volume: IntArray
    buys: IntArray
    sells: IntArray
    imbalance: IntArray


def _allocate(limit: IntArray, qty: IntArray, volume: IntArray, buy: bool) -> IntArray:
    order = np.argsort(-limit if buy else limit, axis=1, kind="stable")
    q = np.take_along_axis(qty, order, axis=1)
    cumulative = np.cumsum(q, axis=1)
    fill = np.minimum(q, np.maximum(0, volume[:, None] - (cumulative - q)))
    out = np.zeros_like(q)
    np.put_along_axis(out, order, fill, axis=1)
    return out


def clear(prev: IntArray, bid: IntArray, bq: IntArray, ask: IntArray, aq: IntArray) -> Clearing:
    """Rows are independent markets; columns are unique agent IDs in priority order.

    One bid and ask per account allowed only if strictly noncrossing. Zero qty ignores limit.
    """
    if not (bid.shape == bq.shape == ask.shape == aq.shape) or bid.ndim != 2 or len(prev) != len(bid):
        raise ValueError("shape mismatch")
    if np.any(bq < 0) or np.any(aq < 0) or np.any((bq > 0) & (bid <= 0)) or np.any((aq > 0) & (ask <= 0)):
        raise ValueError("invalid order")
    if np.any((bq > 0) & (aq > 0) & (bid >= ask)):
        raise ValueError("self-crossing reservation")
    p = np.concatenate(
        [np.where(bq > 0, bid, prev[:, None]), np.where(aq > 0, ask, prev[:, None]), prev[:, None]], axis=1
    )
    order = np.argsort(p, axis=1, kind="stable")
    ps = np.take_along_axis(p, order, axis=1)
    z = np.zeros_like(bq)
    zz = np.zeros_like(prev[:, None])
    buys = np.take_along_axis(np.concatenate([bq, z, zz], axis=1), order, axis=1)
    sells = np.take_along_axis(np.concatenate([z, aq, zz], axis=1), order, axis=1)
    cols = np.arange(ps.shape[1], dtype=np.int64)[None, :]
    change = ps[:, 1:] != ps[:, :-1]
    first = np.maximum.accumulate(
        np.where(np.concatenate([np.ones_like(zz, dtype=bool), change], axis=1), cols, 0), axis=1
    )
    last = np.minimum.accumulate(
        np.where(np.concatenate([change, np.ones_like(zz, dtype=bool)], axis=1), cols, ps.shape[1])[:, ::-1], axis=1
    )[:, ::-1]
    b = np.take_along_axis(np.cumsum(buys[:, ::-1], axis=1)[:, ::-1], first, axis=1)
    s = np.take_along_axis(np.cumsum(sells, axis=1), last, axis=1)
    v = np.minimum(b, s)
    vmax = v.max(axis=1)
    mask = v == vmax[:, None]
    imbalance = np.abs(b - s)
    mask &= imbalance == np.where(mask, imbalance, np.iinfo(np.int64).max).min(axis=1)[:, None]
    distance = np.abs(ps - prev[:, None])
    mask &= distance == np.where(mask, distance, np.iinfo(np.int64).max).min(axis=1)[:, None]
    idx = mask.argmax(axis=1)  # sorted prices, lowest tick last tie
    chosen = np.where(vmax > 0, ps[np.arange(len(ps)), idx], prev)
    buy = _allocate(bid, np.where(bid >= chosen[:, None], bq, 0), vmax, True)
    sell = _allocate(ask, np.where(ask <= chosen[:, None], aq, 0), vmax, False)
    if np.any(buy.sum(axis=1) != vmax) or np.any(sell.sum(axis=1) != vmax) or np.any((buy > 0) & (sell > 0)):
        raise AssertionError("clearing mismatch")
    im = np.where(bid >= chosen[:, None], bq, 0).sum(axis=1) - np.where(ask <= chosen[:, None], aq, 0).sum(axis=1)
    return Clearing(chosen, vmax, buy, sell, im)
