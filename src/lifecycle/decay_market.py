"""D1 isolated extension: stale forecasts with otherwise unchanged rank/market mechanics."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from crowding.ledger import Ledger
from crowding.market import Scenario, avg_corr, innovations
from lifecycle.rank import rank_orders, ranked_clear, tied_sides

FA = NDArray[np.float64]
IA = NDArray[np.int64]


def simulate(
    cfg: Scenario,
    seeds: list[int],
    steps: int = 350,
    warmup: int = 50,
    trace: bool = False,
    priority: str = "random",
    phi: float = 0.8,
    delay: int = 0,
) -> tuple[dict[str, FA], dict[str, FA], dict[str, FA]]:
    if not seeds or steps <= warmup or warmup < 5:
        raise ValueError("invalid run horizon")
    if not 0 <= phi < 1 or delay < 0 or delay >= warmup:
        raise ValueError("invalid aging parameters")
    b = len(seeds)
    n = 60
    ranks = rank_orders(seeds, steps, n, priority)
    k = int(np.floor(30 * cfg.adoption + 0.5))
    rho = np.zeros(n)
    rho[0] = 1
    rho[1 : k + 1] = cfg.rho
    state_noise = innovations(seeds, steps, 1)[:, :, 0]
    fundamental_noise = innovations(seeds, steps, 2)[:, :, 0]
    common = innovations(seeds, steps, 3)
    idio = innovations(seeds, steps, 4, n)
    noise = innovations(seeds, steps, 5, n)
    ledger = Ledger.initialize(b, cfg.cap, cfg.leverage)
    p = np.full(b, 10000, dtype=np.int64)
    logf = np.log(p.astype(float))
    z = np.zeros(b)
    fresh_signal = np.zeros((steps, b, 31))
    used_signal = np.zeros((steps, b, 31))
    state_history = np.zeros((steps, b))
    sigma = 0.003 if phi == 0.8 else 0.005 * np.sqrt(1 - phi**2)
    called = np.zeros((b, n), dtype=bool)
    price = np.zeros((steps + 1, b))
    price[0] = p
    fundamental = price.copy()
    equity = np.zeros_like(price)
    equity[0] = ledger.cash[:, 0] + ledger.shares[:, 0] * p
    volumes = np.zeros((steps, b))
    forced = np.zeros_like(volumes)
    triggers = np.zeros_like(volumes)
    writeoffs = np.zeros_like(volumes)
    outdebt = np.zeros_like(volumes)
    depth = np.zeros_like(volumes)
    shortfall = np.zeros_like(volumes)
    desired = np.zeros_like(volumes)
    fq = np.zeros_like(volumes)
    fn = np.zeros_like(volumes)
    refnot = np.zeros_like(volumes)
    fees = np.zeros_like(volumes)
    conc = np.zeros_like(volumes)
    hold_hhi = np.zeros_like(volumes)
    imbalance = np.zeros_like(volumes)
    requested = np.zeros_like(volumes)
    # Accumulators avoid storing every full agent history; covariances across eligible agents over evaluation periods.
    cx = np.zeros((3, b, 30))
    cs = np.zeros_like(cx)
    cc = np.zeros((3, b, 30, 30))
    account_fields = [
        "desired",
        "submitted",
        "filled",
        "fees_cents",
        "shortfall_cents",
        "tied_sides",
        "tied_submitted",
        "tied_filled",
        "tied_underfilled",
        "tied_rank_sum",
        "tied_limit_sum",
        "inventory_sum",
        "filled_notional_cents",
    ]
    totals = {key: np.zeros((b, 31), dtype=np.int64) for key in account_fields}
    account_start = np.zeros((b, 31), dtype=np.int64)
    account_start_shares = account_start.copy()
    detailed = []
    bank_trace = []
    if trace:
        initial = np.stack([ledger.cash[0], ledger.shares[0], ledger.debt[0]], axis=1)
        bank_trace.append([ledger.bank[0], ledger.loans[0], ledger.fees[0]])
    for t in range(steps):
        logf += z + 0.004 * fundamental_noise[t] + (cfg.shock if t == 175 else 0.0)
        z = phi * z + sigma * state_noise[t] + (0.012 if cfg.pulse and t == 100 else 0.0)
        signal = (0.0 if cfg.placebo else z[:, None]) + 0.005 * (np.sqrt(rho) * common[t] + np.sqrt(1 - rho) * idio[t])
        state_history[t] = z
        fresh_signal[t] = signal[:, :31]
        signal[:, :31] = fresh_signal[t - delay] if t >= delay else 0
        used_signal[t] = signal[:, :31]
        score = 2 * signal
        score[:, 31:41] = 0.35 * (logf[:, None] + 0.015 * idio[t, :, 31:41] - np.log(p[:, None]))
        score[:, 41:46] = 0.5 * np.log(p / price[max(0, t - 5)])[:, None]
        gross = ledger.cash + ledger.shares * p[:, None]
        target = np.rint(np.clip(0.5 + 20 * score, 0.05, 0.95) * gross / p[:, None]).astype(np.int64)
        delta = np.clip(target - ledger.shares, -20, 20)
        delta[:, 52:59] = np.clip(np.rint(6 * idio[t, :, 52:59]), -20, 20).astype(np.int64)
        score[:, 52:59] = 0.002 * np.sign(delta[:, 52:59]) + 0.004 * noise[t, :, 52:59]
        # score bounded only for numerical price construction; out-of-collar limits rejected by reserve.
        limit = p[:, None] * np.exp(np.clip(score, -20, 20))
        bid = np.floor(limit).astype(np.int64)
        ask = np.ceil(limit).astype(np.int64)
        bq = np.maximum(delta, 0)
        aq = np.maximum(-delta, 0)
        center = p[:, None] * np.exp(-0.002 * (ledger.shares[:, 46:52] - 100) / 100)
        bid[:, 46:52] = np.floor(center * 0.998).astype(np.int64)
        ask[:, 46:52] = np.ceil(center * 1.002).astype(np.int64)
        bq[:, 46:52] = cfg.dealer
        aq[:, 46:52] = cfg.dealer
        bq[:, 59] = 0
        aq[:, 59] = 0
        # Called accounts liquidate only after call entered on prior mark; bad debt freezes account.
        bq = np.where(called | (ledger.defaulted > 0), 0, bq)
        aq = np.where(called, ledger.shares, aq)
        aq = np.where(ledger.defaulted > 0, 0, aq)
        ask = np.where(called, 100, ask)
        desired[t] = bq[:, 0] + aq[:, 0]
        if t == warmup:
            account_start = (ledger.cash + ledger.shares * p[:, None] - ledger.debt)[:, :31].copy()
            account_start_shares = ledger.shares[:, :31].copy()
        if t >= warmup:
            totals["desired"] += (bq + aq)[:, :31]
        bq, aq = ledger.reserve(bid, bq, ask, aq)
        requested[t] = bq[:, 0] + aq[:, 0]
        depth[t] = bq.sum(axis=1) + aq.sum(axis=1)
        fill = ranked_clear(p, bid, bq, ask, aq, ranks[t])
        ffee = ledger.settle(fill)
        if t >= warmup:
            bt = tied_sides(bid, (bq > 0) & (bid >= fill.price[:, None]) & (fill.volume[:, None] > 0))
            at = tied_sides(ask, (aq > 0) & (ask <= fill.price[:, None]) & (fill.volume[:, None] > 0))
            additions = {
                "submitted": bq + aq,
                "filled": fill.buys + fill.sells,
                "fees_cents": ffee,
                "shortfall_cents": (fill.buys - fill.sells) * (fill.price - p)[:, None],
                "tied_sides": bt.astype(np.int64) + at,
                "tied_submitted": bq * bt + aq * at,
                "tied_filled": fill.buys * bt + fill.sells * at,
                "tied_underfilled": (bt & (fill.buys < bq)).astype(np.int64) + (at & (fill.sells < aq)),
                "tied_rank_sum": np.argsort(ranks[t], axis=1) * (bt.astype(np.int64) + at),
                "tied_limit_sum": bid * bt + ask * at,
                "inventory_sum": ledger.shares,
                "filled_notional_cents": (fill.buys + fill.sells) * fill.price[:, None],
            }
            for key, value in additions.items():
                totals[key] += value[:, :31]
        fq[t] = (fill.buys + fill.sells)[:, 0]
        fn[t] = fq[t] * fill.price
        refnot[t] = fq[t] * p
        shortfall[t] = (fill.buys[:, 0] - fill.sells[:, 0]) * (fill.price - p)
        fees[t] = ffee[:, 0]
        volumes[t] = fill.volume
        imbalance[t] = fill.imbalance
        forced[t] = np.where(called, fill.sells, 0).sum(axis=1)
        payment, bad = ledger.repay(called)
        writeoffs[t] = bad.sum(axis=1)
        p = fill.price
        price[t + 1] = p
        fundamental[t + 1] = np.exp(logf)
        gross = ledger.cash + ledger.shares * p[:, None]
        neteq = gross - ledger.debt
        new = (ledger.debt > 0) & (neteq < 0.45 * gross) & ~called
        triggers[t] = new.sum(axis=1)
        called = (called | new) & (ledger.debt > 0)
        outdebt[t] = np.where(called, ledger.debt, 0).sum(axis=1)
        equity[t + 1] = neteq[:, 0]
        # System marked wealth includes lender cash, loan asset, fee sink; liabilities offset loan asset.
        if np.any(
            neteq.sum(axis=1) + ledger.bank + ledger.loans + ledger.fees
            != ledger.initial_cash + ledger.initial_shares * p
        ):
            raise AssertionError("system marked wealth")
        if k:
            conc[t] = neteq[:, 1 : k + 1].sum(axis=1) / np.maximum(1, neteq[:, :59].sum(axis=1))
        hold_hhi[t] = ((ledger.shares / ledger.initial_shares[:, None]) ** 2).sum(axis=1)
        if t >= warmup:
            for j, x in enumerate((signal[:, 1:31], ledger.shares[:, 1:31], (bq - aq)[:, 1:31])):
                cx[j] += x
                cs[j] += x * x
                cc[j] += x[:, :, None] * x[:, None, :]
        if trace:
            if b != 1:
                raise ValueError("full trace only for one path")
            detailed.append(
                np.stack(
                    [
                        bid[0],
                        bq[0],
                        ask[0],
                        aq[0],
                        fill.buys[0],
                        fill.sells[0],
                        ledger.cash[0],
                        ledger.shares[0],
                        ledger.debt[0],
                        payment[0],
                        bad[0],
                    ],
                    axis=1,
                )
            )
            bank_trace.append([ledger.bank[0], ledger.loans[0], ledger.fees[0]])
    account_end = neteq[:, :31].copy()
    sl = slice(warmup, None)
    base = equity[warmup]
    end = equity[-1]
    ret = end / base - 1
    passive = 0.5 * (price[-1] / price[warmup] - 1)
    evp = price[warmup:]
    evq = equity[warmup:]

    def dd(x: FA) -> FA:
        return np.asarray(np.max(1 - x / np.maximum.accumulate(x, axis=0), axis=0), dtype=float)

    anchor = min(175, steps - 1)
    post = price[anchor:]
    recovery = np.full(b, np.nan)
    for j in range(b):
        low = int(post[:, j].argmin())
        after = np.flatnonzero(post[low + 1 :, j] >= post[0, j])
        if len(after):
            recovery[j] = low + 1 + after[0]
    mf = fn[sl].sum(axis=0)
    q = fq[sl].sum(axis=0)
    ref = refnot[sl].sum(axis=0)
    sf = shortfall[sl].sum(axis=0)
    metrics = {
        "excess": ret - passive,
        "focal_return": ret,
        "passive_return": passive,
        "gross_return": ret + fees[sl].sum(axis=0) / base,
        "focal_start_equity": base / 100,
        "focal_end_equity": end / 100,
        "focal_turnover": mf / base,
        "focal_fees": fees[sl].sum(axis=0) / 100,
        "focal_drawdown": dd(evq),
        "shortfall_equity_bps": sf / base * 1e4,
        "shortfall_fill_bps": np.divide(sf * 1e4, ref, out=np.full(b, np.nan), where=ref > 0),
        "focal_fill_qty": q,
        "focal_desired_qty": desired[sl].sum(axis=0),
        "focal_unfilled_qty": desired[sl].sum(axis=0) - q,
        "focal_submitted_qty": requested[sl].sum(axis=0),
        "volume": volumes[sl].sum(axis=0),
        "stale_fraction": (volumes[sl] == 0).mean(axis=0),
        "depth": depth[sl].mean(axis=0),
        "abs_imbalance": abs(imbalance[sl]).mean(axis=0),
        "mispricing": abs(np.log(evp / fundamental[warmup:])).mean(axis=0),
        "volatility": np.diff(np.log(evp), axis=0).std(axis=0),
        "drawdown": dd(evp),
        "stress_drawdown": dd(post),
        "forced_qty": forced[sl].sum(axis=0),
        "triggers": triggers[sl].sum(axis=0),
        "cascade_pairs": ((triggers[sl][1:] > 0) & (triggers[sl][:-1] > 0)).sum(axis=0).astype(float),
        "writeoff": writeoffs[sl].sum(axis=0) / 100,
        "defaults": ledger.defaulted.sum(axis=1).astype(float),
        "called_debt": outdebt[-1] / 100,
        "recovery": recovery,
        "overshoot": np.min(np.log(post / fundamental[anchor:]), axis=0),
        "crowd_equity_share": conc[sl].mean(axis=0),
        "hold_hhi": hold_hhi[sl].mean(axis=0),
        "terminal_price": price[-1] / 100,
        "initial_cash": ledger.initial_cash / 100,
        "initial_shares": ledger.initial_shares.astype(float),
    }
    for j, label in enumerate(("signal", "position", "demand")):
        metrics[label + "_corr"], metrics[label + "_pairs"] = avg_corr(cx[j], cs[j], cc[j], steps - warmup)
    paths = {
        "price": price,
        "fundamental": fundamental,
        "equity": equity,
        "volume": volumes,
        "forced": forced,
        "triggers": triggers,
        "called_debt": outdebt,
        "writeoffs": writeoffs,
        "fresh_signal": fresh_signal,
        "used_signal": used_signal,
        "state": state_history,
    }
    if trace:
        paths["ledger"] = np.asarray(detailed, dtype=float)
        paths["initial_ledger"] = np.asarray(initial, dtype=float)
        paths["bank"] = np.asarray(bank_trace, dtype=float)
    if np.any(account_start <= 0):
        raise ValueError("nonpositive warmup equity")
    account_excess = account_end / account_start - 1 - passive[:, None]
    accounts = {key: value.astype(float) for key, value in totals.items()}
    accounts["start_shares"] = account_start_shares.astype(float)
    accounts["end_shares"] = ledger.shares[:, :31].astype(float)
    accounts["mean_shares"] = accounts["inventory_sum"] / (steps - warmup)
    accounts["wealth_change_cents"] = (account_end - account_start).astype(float)
    accounts["start_equity_cents"] = account_start.astype(float)
    accounts["end_equity_cents"] = account_end.astype(float)
    accounts["excess"] = account_excess
    accounts["shortfall_bps"] = totals["shortfall_cents"] / account_start * 10000
    accounts["fill_share"] = np.divide(
        totals["filled"], totals["submitted"], out=np.full_like(account_excess, np.nan), where=totals["submitted"] > 0
    )
    metrics["cohort_excess"] = account_excess.mean(axis=1)
    metrics["peer_excess"] = account_excess[:, 1:].mean(axis=1)
    metrics["focal_peer_gap"] = account_excess[:, 0] - metrics["peer_excess"]
    metrics["weighted_cohort_excess"] = np.average(account_excess, weights=account_start, axis=1)
    metrics["common_excess"] = account_excess[:, : k + 1].mean(axis=1)
    metrics["diverse_excess"] = account_excess[:, k + 1 :].mean(axis=1) if k < 30 else np.full(b, np.nan)
    for key in ("tied_sides", "tied_submitted", "tied_filled", "tied_underfilled"):
        metrics["focal_" + key] = accounts[key][:, 0]
    if trace:
        paths["rank_order"] = ranks[:, 0].astype(float)
    return {key: np.asarray(v, dtype=float) for key, v in metrics.items()}, paths, accounts
