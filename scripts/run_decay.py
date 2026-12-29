"""Registered D1 synthetic aging runner; no historical input reads."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import subprocess
import time
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

from crowding.market import Scenario
from lifecycle.decay_market import simulate
from lifecycle.markout import markout


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def results(data, config):
    rng = np.random.default_rng(config["bootstrap_seed"])
    n = data.seed.nunique()
    draws = rng.integers(0, n, (config["bootstrap_draws"], n))
    base = data[~data.placebo]

    def delta(adopt, phi, col):
        g = base[(base.adoption == adopt) & (base.phi == phi)]
        return g[g.delay == 4].sort_values("seed")[col].to_numpy() - g[g.delay == 0].sort_values("seed")[col].to_numpy()

    def interaction(col):
        return delta(1, 0.8, col) - delta(0, 0.8, col)

    h1 = interaction("hold16")
    contrasts = {
        "D1": h1,
        "D2": delta(1, 0.95, "hold16") - delta(1, 0.2, "hold16"),
        "D3": interaction("excess_per_opportunity_bps"),
        "D4": interaction("deadline16") - h1,
    }
    rows = []
    for name, x in contrasts.items():
        lo, hi = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        rows.append(
            dict(
                hypothesis=name,
                mean=x.mean(),
                lower=lo,
                upper=hi,
                mcse=x.std(ddof=1) / np.sqrt(n),
                p=ttest_1samp(x, 0).pvalue if np.ptp(x) > 0 else np.nan,
                holm=np.nan,
                n=n,
            )
        )
    hyp = pd.DataFrame(rows)
    order = hyp.index[1:][np.argsort(hyp.p.iloc[1:].fillna(1).to_numpy())]
    running = 0.0
    for j, i in enumerate(order):
        p = hyp.loc[i, "p"]
        running = max(running, min(1.0, (len(order) - j) * (p if np.isfinite(p) else 1.0)))
        if np.isfinite(p):
            hyp.loc[i, "holm"] = running
    rows = []
    idcols = ["adoption", "phi", "delay", "placebo"]
    for keys, g in data.groupby(idcols):
        row = dict(zip(idcols, keys, strict=True))
        for col in data.columns:
            if col in idcols + ["seed"]:
                continue
            x = g.sort_values("seed")[col].to_numpy()
            row[col + "_n"] = np.isfinite(x).sum()
            row[col] = np.nanmean(x) if np.isfinite(x).any() else np.nan
            if np.isfinite(x).all():
                row[col + "_lo"], row[col + "_hi"] = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        rows.append(row)
    summary = pd.DataFrame(rows)
    hr = []
    for keys, g in summary.groupby(["adoption", "phi", "placebo"]):
        g = g.sort_values("delay")
        for horizon in config["horizons"]:
            y = g[f"hold{horizon}"].to_numpy()
            ds = g.delay.to_numpy()
            if y[0] <= 0:
                status, lo, hi = "undefined", np.nan, np.nan
            else:
                idx = np.flatnonzero(y <= y[0] * 0.5)
                if len(idx):
                    status, lo, hi = "bracket", ds[idx[0] - 1], ds[idx[0]]
                else:
                    status, lo, hi = "right_censored", ds[-1], np.nan
            hr.append(
                dict(
                    adoption=keys[0],
                    phi=keys[1],
                    placebo=keys[2],
                    horizon=horizon,
                    reference=y[0],
                    status=status,
                    lower_tick=lo,
                    upper_tick=hi,
                )
            )
    return hyp, summary, pd.DataFrame(hr)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["dev", "validation", "locked"], required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    c = json.loads(Path("configs/d1.json").read_text())
    seeds = list(range(c[args.split][0], c[args.split][1] + 1))
    inputs = [Path("configs/d1.json"), Path("studies/D1_decay/DESIGN.md"), Path("scripts/run_decay.py")]
    inputs += sorted(Path("src").glob("*/*.py"))
    meta = dict(
        study="D1_decay",
        evidence="S",
        status="running",
        split=args.split,
        seeds=seeds,
        config=c,
        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        input_hashes={str(p): digest(p) for p in inputs},
        python=platform.python_version(),
        numpy=np.__version__,
        pandas=pd.__version__,
        platform=platform.platform(),
    )
    mf = args.out / "manifest.json"
    mf.write_text(json.dumps(meta, indent=2) + "\n")
    grid = [(*g, False) for g in product(c["adoption"], c["phi"], c["delay"])]
    grid += [(a, 0.8, d, True) for a, d in product([0, 1], c["delay"])]
    start, stop = c["warmup"], c["steps"] - max(c["horizons"]) + 1
    began = time.monotonic()
    rows = []
    for adoption, phi, d, placebo in grid:
        chunks = []
        for idx in range(0, len(seeds), 50):
            batch = seeds[idx : idx + 50]
            m, p, _ = simulate(
                Scenario("D1", adoption=adoption, placebo=placebo),
                batch,
                steps=c["steps"],
                warmup=c["warmup"],
                phi=phi,
                delay=d,
            )
            used = p["used_signal"][:, :, 0]
            fresh = p["fresh_signal"][:, :, 0]
            assert np.array_equal(used[d:], fresh[: len(fresh) - d]) and not np.any(used[:d])
            row = pd.DataFrame(
                {
                    k: m[k]
                    for k in [
                        "excess",
                        "cohort_excess",
                        "focal_fill_qty",
                        "focal_submitted_qty",
                        "focal_fees",
                        "shortfall_equity_bps",
                        "volume",
                        "mispricing",
                        "volatility",
                        "focal_drawdown",
                    ]
                }
            )
            row["excess_per_opportunity_bps"] = row.excess * 1e4 / (c["steps"] - c["warmup"])
            for h in c["horizons"]:
                row[f"hold{h}"] = markout(p["price"], used, start, stop, h)
                row[f"deadline{h}"] = markout(p["price"], used, start, stop, h - d) if h > d else np.nan
                if d == 0:
                    for lag in c["delay"]:
                        stale = np.zeros_like(fresh)
                        stale[lag:] = fresh[: len(fresh) - lag]
                        row[f"fixed_path_hold{h}_lag{lag}"] = markout(p["price"], stale, start, stop, h)
            row["seed"], row["adoption"], row["phi"], row["delay"], row["placebo"] = batch, adoption, phi, d, placebo
            row["markout_opportunities"] = stop - start
            chunks.append(row)
        cell = pd.concat(chunks, ignore_index=True)
        if (
            not np.isfinite(cell[["hold8", "hold16", "hold32", "excess", "cohort_excess"]]).all().all()
            or cell.volume.sum() <= 0
        ):
            raise ValueError("quality gate")
        rows.append(cell)
        pd.concat(rows, ignore_index=True).to_csv(args.out / "seed_metrics.csv", index=False)
        print(adoption, phi, d, placebo, "passed", flush=True)
    data = pd.concat(rows, ignore_index=True)
    h, s, half = results(data, c)
    h.to_csv(args.out / "hypotheses.csv", index=False)
    s.to_csv(args.out / "summary.csv", index=False)
    half.to_csv(args.out / "half_life.csv", index=False)
    meta.update(
        status="complete",
        paths=len(data),
        cells=len(grid),
        runtime_seconds=time.monotonic() - began,
        peak_rss_native=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        output_hashes={p.name: digest(p) for p in args.out.glob("*.csv")},
    )
    mf.write_text(json.dumps(meta, indent=2) + "\n")
    print("complete", len(data), meta["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
