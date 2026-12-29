"""Independent result and provenance checker for D1, without simulator."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp


def verify(root):
    meta = json.loads((root / "manifest.json").read_text())
    c = meta["config"]
    assert meta["status"] == "complete"
    for path, digest in meta["input_hashes"].items():
        assert (
            hashlib.sha256(subprocess.check_output(["git", "show", f'{meta["commit"]}:{path}'])).hexdigest() == digest
        )
    for name, digest in meta["output_hashes"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    d = pd.read_csv(root / "seed_metrics.csv")
    s = pd.read_csv(root / "summary.csv")
    h = pd.read_csv(root / "hypotheses.csv")
    halves = pd.read_csv(root / "half_life.csv")
    keys = ["adoption", "phi", "delay", "placebo"]
    grid = set((*x, False) for x in product(c["adoption"], c["phi"], c["delay"]))
    grid |= {(a, 0.8, lag, True) for a, lag in product([0, 1], c["delay"])}
    assert len(d) == len(grid) * len(meta["seeds"]) == meta["paths"]
    assert not d.duplicated(keys + ["seed"]).any()
    assert set(d.groupby(keys).groups) == grid
    assert (d.markout_opportunities == 269).all()
    np.testing.assert_allclose(d.excess_per_opportunity_bps, d.excess * 10000 / (c["steps"] - c["warmup"]))
    for h_ in c["horizons"]:
        assert d.loc[d.delay >= h_, f"deadline{h_}"].isna().all()
        assert np.isfinite(d.loc[d.delay < h_, f"deadline{h_}"]).all()
        assert np.isfinite(d[f"hold{h_}"]).all()
        np.testing.assert_allclose(d.loc[d.delay == 0, f"hold{h_}"], d.loc[d.delay == 0, f"deadline{h_}"])
        np.testing.assert_allclose(d.loc[d.delay == 0, f"hold{h_}"], d.loc[d.delay == 0, f"fixed_path_hold{h_}_lag0"])
    n = len(meta["seeds"])
    rng = np.random.default_rng(c["bootstrap_seed"])
    draws = rng.integers(0, n, (c["bootstrap_draws"], n))
    for group, g in d.groupby(keys):
        assert sorted(g.seed) == meta["seeds"]
        row = s[(s.adoption == group[0]) & (s.phi == group[1]) & (s.delay == group[2]) & (s.placebo == group[3])].iloc[
            0
        ]
        for col in d.columns:
            if col in keys + ["seed"]:
                continue
            x = g.sort_values("seed")[col].to_numpy()
            count = int(np.isfinite(x).sum())
            assert count == row[col + "_n"]
            np.testing.assert_allclose(row[col], np.nanmean(x) if count else np.nan, equal_nan=True, atol=1e-10)
            if count == n:
                expected = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
                np.testing.assert_allclose([row[col + "_lo"], row[col + "_hi"]], expected, atol=1e-9)

    def delta(adoption, phi, col):
        w = d[(~d.placebo) & (d.adoption == adoption) & (d.phi == phi)].pivot(index="seed", columns="delay", values=col)
        return (w[4] - w[0]).to_numpy()

    def inter(col):
        return delta(1, 0.8, col) - delta(0, 0.8, col)

    cs = [
        inter("hold16"),
        delta(1, 0.95, "hold16") - delta(1, 0.2, "hold16"),
        inter("excess_per_opportunity_bps"),
        inter("deadline16") - inter("hold16"),
    ]
    ps = []
    for i, x in enumerate(cs, 1):
        row = h[h.hypothesis == f"D{i}"].iloc[0]
        lo, hi = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        p = ttest_1samp(x, 0).pvalue if np.ptp(x) > 0 else np.nan
        ps.append(p)
        np.testing.assert_allclose(
            [row["mean"], row.lower, row.upper, row.mcse, row.p],
            [x.mean(), lo, hi, x.std(ddof=1) / np.sqrt(n), p],
            equal_nan=True,
        )
    ps = np.array(ps[1:])
    order = np.argsort(np.nan_to_num(ps, nan=1))
    out = np.empty(3)
    out[order] = np.minimum(1, np.maximum.accumulate(np.nan_to_num(ps[order], nan=1) * np.arange(3, 0, -1)))
    out[np.isnan(ps)] = np.nan
    np.testing.assert_allclose(h.holm.iloc[1:], out, equal_nan=True)
    for row in halves.itertuples(index=False):
        g = s[(s.adoption == row.adoption) & (s.phi == row.phi) & (s.placebo == row.placebo)].sort_values("delay")
        y = g[f"hold{row.horizon}"].to_numpy()
        ds = g.delay.to_numpy()
        np.testing.assert_allclose(row.reference, y[0])
        ix = np.where(y <= y[0] / 2)[0]
        if y[0] <= 0:
            assert row.status == "undefined" and np.isnan(row.lower_tick) and np.isnan(row.upper_tick)
        elif len(ix):
            assert row.status == "bracket" and row.lower_tick == ds[ix[0] - 1] and row.upper_tick == ds[ix[0]]
        else:
            assert row.status == "right_censored" and row.lower_tick == ds[-1] and np.isnan(row.upper_tick)
    a13root = Path("results/a13_aggregate")
    bridge = json.loads((a13root / "manifest.json").read_text())
    assert bridge["evidence"] == "D"
    assert hashlib.sha256((a13root / "markouts.csv").read_bytes()).hexdigest() == bridge["output_sha256"]
    public = pd.read_csv(a13root / "markouts.csv")
    assert len(public) == 18 and (public.evidence == "D").all()
    assert (public.candidates - public.omitted == public.n).all()
    print(
        "D1 verified", len(d), "paths,", len(grid), "cells,", len(halves), "half-life classifications and A13 aggregate"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("results/d1_locked"))
    verify(p.parse_args().out)
