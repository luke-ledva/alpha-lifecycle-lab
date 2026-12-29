"""Causal timing contract; marks use time-boundary indices (not fill prices)."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FA = NDArray[np.float64]


def markout(prices: FA, signal: FA, start: int, stop: int, hold: int) -> FA:
    """Fixed decision indices [start,stop); hold in positive synthetic auctions."""
    if hold <= 0 or start < 0 or stop <= start or stop + hold > len(prices) or stop > len(signal):
        raise ValueError("infeasible markout horizon")
    if np.any(prices <= 0):
        raise ValueError("nonpositive mark")
    return np.asarray(
        (np.sign(signal[start:stop]) * np.log(prices[start + hold : stop + hold] / prices[start:stop]) * 1e4).mean(
            axis=0
        ),
        dtype=float,
    )
