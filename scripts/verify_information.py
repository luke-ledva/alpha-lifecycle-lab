"""Recompute I1 provenance, cohort accounting and inference without simulation."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t, ttest_1samp


def verify(root, corrected):
    meta = json.loads((root / "manifest.json").read_text())
    c = meta["config"]
    assert meta["status"] == "complete" and meta["split"] == "locked"
    for path, digest in meta["input_hashes"].items():
        assert (
            hashlib.sha256(subprocess.check_output(["git", "show", f'{meta["commit"]}:{path}'])).hexdigest() == digest
        )
    for name, digest in meta["output_hashes"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    d = pd.read_csv(root / "seed_metrics.csv")
    repair = json.loads((corrected / "manifest.json").read_text())
    for file, key in (
        ("manifest.json", "source_manifest_sha256"),
        ("seed_metrics.csv", "source_seed_sha256"),
        ("summary.csv", "source_summary_sha256"),
    ):
        assert hashlib.sha256((root / file).read_bytes()).hexdigest() == repair[key]
    assert hashlib.sha256((corrected / "summary.csv").read_bytes()).hexdigest() == repair["output_sha256"]
    assert (
        hashlib.sha256(Path("scripts/correct_information_summary.py").read_bytes()).hexdigest()
        == repair["correction_script_sha256"]
    )
    s = pd.read_csv(corrected / "summary.csv")
    f = pd.read_csv(root / "frontier.csv")
    h = pd.read_csv(root / "hypotheses.csv")
    ids = ["noise_scale", "delay", "adoption", "dealer", "priority", "placebo"]
    expected = {(*x, "random", "none") for x in product(c["noise"], c["delay"], c["adoption"], c["dealers"])}
    expected |= {(q, lag, 1, 4, r, "none") for (q, lag), r in product([(1.5, 0), (0.5, 2)], ["first", "last"])}
    expected |= {(q, lag, 1, 4, "random", p) for (q, lag), p in product([(1.5, 0), (0.5, 2)], ["focal", "all"])}
    n = len(meta["seeds"])
    assert len(d) == len(expected) * n == 20800 and len(s) == 104 and len(f) == 96
    assert not d.duplicated(ids + ["seed"]).any()
    groups = {k: g.sort_values("seed") for k, g in d.groupby(ids)}
    assert set(groups) == expected
    assert meta["seeds"] == list(range(3100, 3300))
    assert (d.generated_qty == d.delivered_qty + d.pending_qty).all()
    assert (d.eval_decision_qty == d.eval_delivered_qty + d.pending_qty).all()
    assert (d.focal_desired_qty == d.eval_delivered_qty + d.carry_in_qty).all()
    assert (d.pending_messages == d.delay).all()
    assert (d.generated_messages == d.delivered_messages + d.pending_messages).all()
    assert (d.eval_decision_messages == d.eval_delivered_messages + d.pending_messages).all()
    assert (d.eval_arrival_messages == d.eval_delivered_messages + d.carry_in_messages).all()
    assert (d.pending_remaining_lag == d.delay * (d.delay + 1) // 2).all()
    assert (d.no_arrival_total == d.delay).all()
    assert (
        d[["no_arrival", "abstain", "collar", "fully_clipped", "partly_clipped", "eligible"]].sum(axis=1) == 300
    ).all()
    assert (d[["not_submitted", "zero_fill", "partial_fill", "full_fill"]].sum(axis=1) == 300).all()
    assert (d.focal_fill_qty <= d.focal_submitted_qty).all() and (d.focal_submitted_qty <= d.focal_desired_qty).all()
    np.testing.assert_allclose(d.decision_cost_cents, d.latency_cost_cents + d.arrival_cost_cents, atol=1e-9)
    np.testing.assert_allclose(d.decision_equity_bps, d.latency_equity_bps + d.arrival_equity_bps, atol=1e-9)
    np.testing.assert_allclose(
        d.decision_fill_bps, d.latency_decision_bps + d.arrival_decision_bps, atol=1e-9, equal_nan=True
    )
    np.testing.assert_allclose(d.excess, d.focal_return - d.passive_return, atol=1e-12)
    np.testing.assert_allclose(d.focal_return, d.focal_end_equity / d.focal_start_equity - 1, atol=1e-12)
    draws = np.random.default_rng(c["bootstrap_seed"]).integers(0, n, (c["bootstrap_draws"], n))

    def check(row, x):
        bounds = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        p = ttest_1samp(x, 0).pvalue if np.ptp(x) > 0 else np.nan
        np.testing.assert_allclose(
            [row["mean"], row.lower, row.upper, row.mcse, row.p],
            [x.mean(), *bounds, x.std(ddof=1) / np.sqrt(n), p],
            atol=1e-12,
            equal_nan=True,
        )
        return p

    def val(q, lag, a=1, dealer=4, r="random"):
        return groups[q, lag, a, dealer, r, "none"].excess.to_numpy()

    contrasts = [
        val(1.5, 0) - val(0.5, 2),
        val(0.5, 2) - val(0.5, 0) - val(1.5, 2) + val(1.5, 0),
        val(1.5, 0, dealer=12) - val(0.5, 2, dealer=12) - val(1.5, 0) + val(0.5, 2),
        val(1.5, 0, r="first") - val(0.5, 2, r="first") - val(1.5, 0, r="last") + val(0.5, 2, r="last"),
    ]
    ps = np.array([check(h[h.hypothesis == f"I{i}"].iloc[0], x) for i, x in enumerate(contrasts, 1)])[1:]
    order = np.argsort(np.nan_to_num(ps, nan=1))
    holm = np.empty(3)
    holm[order] = np.minimum(1, np.maximum.accumulate(np.nan_to_num(ps[order], nan=1) * np.arange(3, 0, -1)))
    holm[np.isnan(ps)] = np.nan
    np.testing.assert_allclose(h.holm.iloc[1:], holm, equal_nan=True)
    for key, g in groups.items():
        assert g.seed.tolist() == meta["seeds"]
        row = s.set_index(ids).loc[key]
        for col in d.columns.difference(ids + ["seed"]):
            x = g[col].to_numpy()
            count = np.isfinite(x).sum()
            assert row[col + "_finite_n"] == count
            np.testing.assert_allclose(row[col], np.nanmean(x) if count else np.nan, atol=1e-9, equal_nan=True)
            if col + "_lo" in row and count == n:
                np.testing.assert_allclose(
                    [row[col + "_lo"], row[col + "_hi"]], np.quantile(x[draws].mean(axis=1), [0.025, 0.975]), atol=1e-9
                )
        np.testing.assert_allclose(row.worst5_mean, np.sort(g.excess.to_numpy())[:10].mean())
        q, lag, a, dealer, r, p = key
        if r == "random" and p == "none":
            row = f.set_index(ids).loc[key]
            x = g.excess.to_numpy() - val(1, 0, a, dealer)
            check(row, x)
            half = t.ppf(1 - 0.05 / 180, n - 1) * x.std(ddof=1) / np.sqrt(n)
            lo, hi = x.mean() - half, x.mean() + half
            status = (
                "reference"
                if (q, lag) == (1, 0)
                else "positive"
                if lo > 0
                else "negative"
                if hi < 0
                else "inconclusive"
            )
            if np.ptp(x) == 0 and status != "reference":
                lo = hi = np.nan
                status = "inconclusive"
            np.testing.assert_allclose(
                [row.simultaneous_lower, row.simultaneous_upper], [lo, hi], atol=1e-12, equal_nan=True
            )
            assert row.status == status
    print("I1 verified:", len(d), "paths,", len(groups), "cells, 90 simultaneous comparisons")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("results/i1_locked"))
    ap.add_argument("--corrected", type=Path, default=Path("results/i1_summary_corrected"))
    args = ap.parse_args()
    verify(args.out, args.corrected)
