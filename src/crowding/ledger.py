"""Integer cash/share/credit ledger; no free liquidity or borrowing."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from crowding.auction import Clearing, IntArray, fee_per_share


@dataclass
class Ledger:
    cash: IntArray
    shares: IntArray
    debt: IntArray
    bank: IntArray
    loans: IntArray
    fees: IntArray
    initial_cash: IntArray
    initial_shares: IntArray
    defaulted: IntArray

    @classmethod
    def initialize(cls, batch: int, capacity: float, leveraged: bool) -> Ledger:
        cash = np.full((batch, 60), 1_000_000, dtype=np.int64)
        shares = np.full_like(cash, 100)
        cash[:, 59] = 90_000_000
        shares[:, 59] = 9000
        new_shares = int(100 * capacity)
        new_cash = int(1_000_000 * capacity)
        cash[:, 59] -= 30 * (new_cash - 1_000_000)
        shares[:, 59] -= 30 * (new_shares - 100)
        cash[:, 1:31] = new_cash
        shares[:, 1:31] = new_shares
        bank = np.full(batch, 90_000_000, dtype=np.int64)
        debt = np.zeros_like(cash)
        initial_cash = cash.sum(axis=1) + bank
        initial_shares = shares.sum(axis=1)
        if leveraged:
            debt[:, 1:31] = new_cash + new_shares * 10000
            bank -= debt.sum(axis=1)
            cash += debt
        result = cls(
            cash,
            shares,
            debt,
            bank,
            debt.sum(axis=1),
            np.zeros(batch, dtype=np.int64),
            initial_cash,
            initial_shares,
            np.zeros_like(cash),
        )
        result.check()
        return result

    def check(self) -> None:
        if any(np.any(x < 0) for x in (self.cash, self.shares, self.debt, self.bank, self.loans, self.fees)):
            raise AssertionError("negative account resource")
        if np.any(self.cash.sum(axis=1) + self.bank + self.fees != self.initial_cash):
            raise AssertionError("cash conservation")
        if np.any(self.shares.sum(axis=1) != self.initial_shares) or np.any(self.debt.sum(axis=1) != self.loans):
            raise AssertionError("share or credit conservation")

    def reserve(self, bid: IntArray, bq: IntArray, ask: IntArray, aq: IntArray) -> tuple[IntArray, IntArray]:
        valid_b = (bid >= 100) & (bid <= 1_000_000)
        valid_a = (ask >= 100) & (ask <= 1_000_000)
        b = np.where(valid_b, np.minimum(bq, self.cash // np.maximum(1, bid + fee_per_share(bid))), 0)
        a = np.where(valid_a, np.minimum(aq, self.shares), 0)
        return b, a

    def settle(self, fill: Clearing) -> IntArray:
        if np.any(fill.buys < 0) or np.any(fill.sells < 0) or np.any(fill.buys.sum(axis=1) != fill.sells.sum(axis=1)):
            raise ValueError("invalid balanced fill")
        price = fill.price[:, None]
        q = fill.buys + fill.sells
        cost = q * fee_per_share(price)
        self.cash += (fill.sells - fill.buys) * price - cost
        self.shares += fill.buys - fill.sells
        self.fees += cost.sum(axis=1)
        self.check()
        return cost

    def repay(self, called: NDArrayBool) -> tuple[IntArray, IntArray]:
        repayment = np.where(called, np.minimum(self.cash, self.debt), 0)
        self.cash -= repayment
        self.debt -= repayment
        self.bank += repayment.sum(axis=1)
        self.loans -= repayment.sum(axis=1)
        bad = called & (self.shares == 0) & (self.cash == 0) & (self.debt > 0)
        writeoff = np.where(bad, self.debt, 0)
        self.debt -= writeoff
        self.loans -= writeoff.sum(axis=1)
        self.defaulted += bad
        self.check()
        return repayment, writeoff


NDArrayBool = np.ndarray[tuple[int, ...], np.dtype[np.bool_]]
