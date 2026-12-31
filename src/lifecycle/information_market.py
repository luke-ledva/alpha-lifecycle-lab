"""Information delivery study extension of vendored crowding.market; see NOTICE and P1 design."""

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
    priority: str = "first",
    *,
    noise_scale: float = 1.0,
    delay: int = 0,
    placebo: str = "none",
    future_perturb: int | None = None,
) -> tuple[dict[str, FA], dict[str, FA], dict[str, FA]]:
    if not seeds or steps <= warmup or warmup < 5:
        raise ValueError("invalid run horizon")
    if (
        cfg.leverage
        or cfg.placebo
        or delay not in (0, 1, 2, 4)
        or noise_scale <= 0
        or placebo not in ("none", "focal", "all")
        or warmup < delay
    ):
        raise ValueError("invalid I1 treatment")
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
    # Write-once decision slots. Delivery reads only a previously written slot.
    messages = np.zeros((steps, b, 5), dtype=np.int64)
    obs = np.zeros((steps, b))
    truth = np.zeros_like(obs)
    peers = np.zeros((steps, b, 30))
    arrived = np.zeros_like(messages)
    arrival_obs = np.full_like(obs, np.nan)
    reason = np.zeros((steps, b), dtype=np.int64)
    fill_reason = np.zeros_like(reason)
    latency_cost = np.zeros_like(obs)
    decision_ref = np.zeros_like(obs)
    for t in range(steps):
        if future_perturb is not None and t >= future_perturb:
            state_noise[t] += 1
            fundamental_noise[t] += 1
        logf += z + 0.004 * fundamental_noise[t] + (cfg.shock if t == 175 else 0.0)
        z = 0.8 * z + 0.003 * state_noise[t] + (0.012 if cfg.pulse and t == 100 else 0.0)
        signal = (0.0 if cfg.placebo else z[:, None]) + 0.005 * (np.sqrt(rho) * common[t] + np.sqrt(1 - rho) * idio[t])
        if placebo == "all":
            signal = 0.005 * (np.sqrt(rho) * common[t] + np.sqrt(1 - rho) * idio[t])
        if noise_scale != 1 or placebo != "none":
            signal[:, 0] = (z if placebo == "none" else np.zeros_like(z)) + 0.005 * noise_scale * common[t, :, 0]
        obs[t], truth[t], peers[t] = signal[:, 0], z, signal[:, 1:31]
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
        messages[t] = np.stack([bid[:, 0], bq[:, 0], ask[:, 0], aq[:, 0], p], axis=1)
        if t >= delay:
            arrived[t] = messages[t - delay]
            arrival_obs[t] = obs[t - delay]
            bid[:, 0], bq[:, 0], ask[:, 0], aq[:, 0], _ = arrived[t].T
        else:
            bid[:, 0], ask[:, 0], bq[:, 0], aq[:, 0] = 0, 0, 0, 0
            arrived[t, :, 4] = p
        desired[t] = bq[:, 0] + aq[:, 0]
        valid = ((bq[:, 0] == 0) | ((bid[:, 0] >= 100) & (bid[:, 0] <= 1000000))) & (
            (aq[:, 0] == 0) | ((ask[:, 0] >= 100) & (ask[:, 0] <= 1000000))
        )
        if t == warmup:
            account_start = (ledger.cash + ledger.shares * p[:, None] - ledger.debt)[:, :31].copy()
            account_start_shares = ledger.shares[:, :31].copy()
        if t >= warmup:
            totals["desired"] += (bq + aq)[:, :31]
        bq, aq = ledger.reserve(bid, bq, ask, aq)
        requested[t] = bq[:, 0] + aq[:, 0]
        # 0 no message, 1 abstain, 2 collar, 3 fully clipped, 4 partial clip, 5 eligible.
        reason[t] = np.where(
            t < delay,
            0,
            np.where(
                desired[t] == 0,
                1,
                np.where(~valid, 2, np.where(requested[t] == 0, 3, np.where(requested[t] < desired[t], 4, 5))),
            ),
        )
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
        fill_reason[t] = np.where(requested[t] == 0, 0, np.where(fq[t] == 0, 1, np.where(fq[t] < requested[t], 2, 3)))
        latency_cost[t] = (fill.buys[:, 0] - fill.sells[:, 0]) * (p - arrived[t, :, 4])
        decision_ref[t] = fq[t] * arrived[t, :, 4]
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
    gen = messages[:, :, 1] + messages[:, :, 3]
    stop = steps - delay
    pending = gen[stop:].sum(axis=0)
    delivered = gen[warmup:stop].sum(axis=0)
    carry = gen[warmup - delay : warmup].sum(axis=0)
    if not (
        np.array_equal(gen[warmup:].sum(axis=0), delivered + pending)
        and np.array_equal(desired[sl].sum(axis=0), delivered + carry)
        and np.array_equal(gen.sum(axis=0), desired.sum(axis=0) + pending)
    ):
        raise AssertionError("message quantity conservation")
    dr = decision_ref[sl].sum(axis=0)
    lc = latency_cost[sl].sum(axis=0)
    metrics.update(
        {
            "generated_messages": np.full(b, steps),
            "delivered_messages": np.full(b, stop),
            "pending_messages": np.full(b, delay),
            "eval_decision_messages": np.full(b, steps - warmup),
            "eval_delivered_messages": np.full(b, stop - warmup),
            "carry_in_messages": np.full(b, delay),
            "eval_arrival_messages": np.full(b, steps - warmup),
            "pending_nonzero": (gen[stop:] > 0).sum(axis=0),
            "pending_qty": pending,
            "pending_remaining_lag": np.full(b, delay * (delay + 1) // 2),
            "generated_qty": gen.sum(axis=0),
            "delivered_qty": desired.sum(axis=0),
            "eval_decision_qty": gen[sl].sum(axis=0),
            "eval_delivered_qty": delivered,
            "carry_in_qty": carry,
            "latency_cost_cents": lc,
            "arrival_cost_cents": sf,
            "decision_cost_cents": lc + sf,
            "decision_ref_cents": dr,
            "latency_equity_bps": lc / base * 1e4,
            "arrival_equity_bps": sf / base * 1e4,
            "decision_equity_bps": (lc + sf) / base * 1e4,
            "latency_decision_bps": np.divide(lc * 1e4, dr, out=np.full(b, np.nan), where=dr > 0),
            "arrival_decision_bps": np.divide(sf * 1e4, dr, out=np.full(b, np.nan), where=dr > 0),
            "decision_fill_bps": np.divide((lc + sf) * 1e4, dr, out=np.full(b, np.nan), where=dr > 0),
            "no_arrival_total": (reason == 0).sum(axis=0),
        }
    )
    for idx, label in enumerate(("no_arrival", "abstain", "collar", "fully_clipped", "partly_clipped", "eligible")):
        metrics[label] = (reason[sl] == idx).sum(axis=0).astype(float)
    for idx, label in enumerate(("not_submitted", "zero_fill", "partial_fill", "full_fill")):
        metrics[label] = (fill_reason[sl] == idx).sum(axis=0).astype(float)
    for label, observed in (("decision", obs[sl]), ("arrival", arrival_obs[sl])):
        tval = truth[sl]
        ok = np.isfinite(observed) & (observed != 0) & (tval != 0)
        metrics[label + "_rmse"] = np.sqrt(np.nanmean((observed - tval) ** 2, axis=0))
        metrics[label + "_accuracy"] = np.divide(
            (ok & (np.sign(observed) == np.sign(tval))).sum(axis=0),
            ok.sum(axis=0),
            out=np.full(b, np.nan),
            where=ok.sum(axis=0) > 0,
        )
        metrics[label + "_accuracy_n"] = ok.sum(axis=0).astype(float)
        metrics[label + "_ties"] = (np.isfinite(observed) & ~ok).sum(axis=0).astype(float)
        metrics[label + "_signal_std"] = np.nanstd(observed, axis=0)
    x = obs[sl] - obs[sl].mean(axis=0)
    y = peers[sl] - peers[sl].mean(axis=0)
    denom = np.sqrt((x * x).sum(axis=0)[:, None] * (y * y).sum(axis=0))
    cor = np.divide((x[:, :, None] * y).sum(axis=0), denom, out=np.full_like(denom, np.nan), where=denom > 0)
    metrics["focal_signal_corr"] = np.nanmean(cor, axis=1)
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
        paths.update(
            {
                "messages": messages[:, 0].astype(float),
                "arrived": arrived[:, 0].astype(float),
                "observation": obs[:, 0],
                "arrival_observation": arrival_obs[:, 0],
                "truth": truth[:, 0],
                "arrival_id": np.where(np.arange(steps) >= delay, np.arange(steps) - delay, -1).astype(float),
                "reason": reason[:, 0].astype(float),
                "fill_reason": fill_reason[:, 0].astype(float),
                "latency_cost": latency_cost[:, 0],
                "arrival_cost": shortfall[:, 0],
            }
        )
    return {key: np.asarray(v, dtype=float) for key, v in metrics.items()}, paths, accounts
