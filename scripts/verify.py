"""Independent offline result reconciliation; no simulator import or rerun."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def check(path):
    m = json.loads((path / "manifest.json").read_text())
    assert m["status"] == "complete"
    for name, h in m["input_hashes"].items():
        # Frozen commit blobs preserve provenance even if later studies add files.
        raw = subprocess.check_output(["git", "show", f'{m["commit"]}:{name}'])
        assert hashlib.sha256(raw).hexdigest() == h, name
    for name, h in m["output_hashes"].items():
        assert hashlib.sha256((path / name).read_bytes()).hexdigest() == h, name
    d = pd.read_csv(path / "seed_metrics.csv")
    a = pd.read_csv(path / "account_metrics.csv")
    s = pd.read_csv(path / "summary.csv")
    h = pd.read_csv(path / "hypotheses.csv")
    c = m["config"]
    keys = ["adoption", "dealer", "priority", "seed"]
    assert len(d) == m["paths"] == len(m["seeds"]) * len(c["adoption"]) * len(c["dealers"]) * len(c["priority"])
    assert len(a) == m["account_rows"] == len(d) * 31
    assert not d.duplicated(keys).any() and not a.duplicated(keys + ["agent"]).any()
    for _, g in d.groupby(keys[:3]):
        assert sorted(g.seed) == m["seeds"]
    for _, g in a.groupby(keys):
        assert sorted(g.agent) == list(range(31))
    assert (a.filled <= a.submitted).all() and (a.submitted <= a.desired).all()
    assert (a.tied_filled <= a.tied_submitted).all() and (a.tied_submitted <= a.submitted).all()
    g = a.merge(d[keys + ["passive_return"]], on=keys, validate="many_to_one")
    np.testing.assert_allclose(g.excess, g.end_equity_cents / g.start_equity_cents - 1 - g.passive_return, atol=1e-12)
    np.testing.assert_allclose(g.shortfall_bps, g.shortfall_cents / g.start_equity_cents * 1e4, atol=1e-10)
    focal = a[a.agent == 0].merge(d, on=keys, validate="one_to_one")
    np.testing.assert_allclose(focal.excess_x, focal.excess_y, atol=1e-12)
    np.testing.assert_allclose(focal.shortfall_bps, focal.shortfall_equity_bps)
    for ac, met in [
        ("desired", "focal_desired_qty"),
        ("submitted", "focal_submitted_qty"),
        ("filled", "focal_fill_qty"),
    ]:
        assert (focal[ac] == focal[met]).all()
    np.testing.assert_allclose(focal.fees_cents / 100, focal.focal_fees)
    merged = a.groupby(keys).excess.mean().rename("avg").reset_index().merge(d, on=keys)
    np.testing.assert_allclose(merged.avg, merged.cohort_excess, atol=1e-12)
    peers = a[a.agent > 0].groupby(keys).excess.mean().rename("avg").reset_index().merge(d, on=keys)
    np.testing.assert_allclose(peers.avg, peers.peer_excess, atol=1e-12)
    np.testing.assert_allclose(d.excess - d.peer_excess, d.focal_peer_gap, atol=1e-12)
    rng = np.random.default_rng(c["bootstrap_seed"])
    n = len(m["seeds"])
    ix = rng.integers(0, n, (c["bootstrap_draws"], n))
    for row in s.itertuples(index=False):
        cell = d.loc[
            (d.adoption == row.adoption) & (d.dealer == row.dealer) & (d.priority == row.priority)
        ].sort_values("seed")
        for col in d.columns:
            if col in s.columns and col not in keys and col != "n":
                x = cell[col].to_numpy()
                expected = np.nanmean(x) if np.isfinite(x).any() else np.nan
                np.testing.assert_allclose(getattr(row, col), expected, atol=1e-10, equal_nan=True)
                assert getattr(row, col + "_n") == int(np.isfinite(x).sum())
                if np.isfinite(x).all():
                    lo, hi = np.quantile(x[ix].mean(axis=1), [0.025, 0.975])
                    np.testing.assert_allclose(
                        [getattr(row, col + "_lo"), getattr(row, col + "_hi")], [lo, hi], atol=1e-10
                    )
    for dcap in c["dealers"]:
        wide = d[d.dealer == dcap].pivot(index="seed", columns=["priority", "adoption"])

        def delta(metric, mode, wide=wide):
            return (wide[(metric, mode, 1)] - wide[(metric, mode, 0)]).to_numpy()

        vals = [
            delta("excess", "first") - delta("excess", "random"),
            delta("excess", "first") - delta("excess", "last"),
            delta("cohort_excess", "random"),
            delta("focal_peer_gap", "random"),
            delta("shortfall_equity_bps", "random"),
        ]
        pvalues = []
        for i, x in enumerate(vals, 1):
            row = h[(h.dealer == dcap) & (h.hypothesis == f"P{i}")].iloc[0]
            lo, hi = np.quantile(x[ix].mean(axis=1), [0.025, 0.975])
            np.testing.assert_allclose(
                [row["mean"], row.lower, row.upper, row.mcse], [x.mean(), lo, hi, x.std(ddof=1) / np.sqrt(n)]
            )
            p = stats.ttest_1samp(x, 0).pvalue if dcap == 4 and np.ptp(x) > 0 else np.nan
            np.testing.assert_allclose(row.p, p, equal_nan=True)
            pvalues.append(p)
        if dcap == 4:
            ps = np.array(pvalues[1:])
            order = np.argsort(np.nan_to_num(ps, nan=1))
            adjusted = np.empty(4)
            adjusted[order] = np.minimum(
                1, np.maximum.accumulate(np.nan_to_num(ps[order], nan=1) * np.arange(4, 0, -1))
            )
            adjusted[np.isnan(ps)] = np.nan
            observed = h[(h.dealer == 4) & (h.hypothesis != "P1")].sort_values("hypothesis").holm
            np.testing.assert_allclose(observed, adjusted, equal_nan=True)
    print(f"Verified {len(d)} paths, {len(a)} informed account rows, source/output hashes and paired inference.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("results/p1_locked"))
    check(p.parse_args().out)
