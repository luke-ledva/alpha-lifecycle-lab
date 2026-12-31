"""Frozen I1 runner: paired synthetic paths, immutable first-attempt output directory."""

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
from scipy.stats import t, ttest_1samp

from crowding.market import Scenario
from lifecycle.information_market import simulate

IDS = ["noise_scale", "delay", "adoption", "dealer", "priority", "placebo"]


def grid(c):
    cells = [(*x, "random", "none") for x in product(c["noise"], c["delay"], c["adoption"], c["dealers"])]
    cells += [(q, d, 1, 4, r, "none") for (q, d), r in product([(1.5, 0), (0.5, 2)], ["first", "last"])]
    cells += [(q, d, 1, 4, "random", p) for (q, d), p in product([(1.5, 0), (0.5, 2)], ["focal", "all"])]
    return cells


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def results(data, c):
    n = data.seed.nunique()
    draws = np.random.default_rng(c["bootstrap_seed"]).integers(0, n, (c["bootstrap_draws"], n))
    grouped = {key: g.sort_values("seed") for key, g in data.groupby(IDS)}

    def get(q, d, a=1, liquidity=4, r="random", p="none"):
        return grouped[q, d, a, liquidity, r, p].excess.to_numpy()

    def profile(liquidity=4, r="random"):
        return get(1.5, 0, liquidity=liquidity, r=r) - get(0.5, 2, liquidity=liquidity, r=r)

    def estimate(x):
        lo, hi = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        return dict(
            mean=x.mean(),
            lower=lo,
            upper=hi,
            mcse=x.std(ddof=1) / np.sqrt(n),
            p=ttest_1samp(x, 0).pvalue if np.ptp(x) > 0 else np.nan,
            n=n,
        )

    contrasts = {
        "I1": profile(),
        "I2": (get(0.5, 2) - get(0.5, 0)) - (get(1.5, 2) - get(1.5, 0)),
        "I3": profile(12) - profile(),
        "I4": profile(r="first") - profile(r="last"),
    }
    h = pd.DataFrame([dict(hypothesis=k, **estimate(x), holm=np.nan) for k, x in contrasts.items()])
    order = h.index[1:][np.argsort(h.p.iloc[1:].fillna(1).to_numpy())]
    running = 0.0
    for j, i in enumerate(order):
        p = h.loc[i, "p"]
        running = max(running, min(1, (3 - j) * (p if np.isfinite(p) else 1)))
        if np.isfinite(p):
            h.loc[i, "holm"] = running
    summary = []
    frontier = []
    for key, g in grouped.items():
        row = dict(zip(IDS, key, strict=True))
        for col in g.columns.difference(IDS + ["seed"]):
            x = g[col].to_numpy()
            row[col] = np.nanmean(x) if np.isfinite(x).any() else np.nan
            row[col + "_n"] = np.isfinite(x).sum()
            if (
                col
                in ("excess", "focal_drawdown", "decision_rmse", "arrival_rmse", "decision_equity_bps", "cohort_excess")
                and np.isfinite(x).all()
            ):
                row[col + "_lo"], row[col + "_hi"] = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        row["worst5_mean"] = np.sort(g.excess.to_numpy())[: int(np.ceil(0.05 * n))].mean()
        summary.append(row)
        q, d, a, liquidity, r, p = key
        if r == "random" and p == "none":
            x = get(q, d, a, liquidity) - get(1, 0, a, liquidity)
            e = estimate(x)
            half = t.ppf(1 - 0.05 / (2 * c["frontier_family"]), n - 1) * e["mcse"]
            lo, hi = e["mean"] - half, e["mean"] + half
            if q == 1 and d == 0:
                status = "reference"
            elif np.ptp(x) == 0:
                status = "inconclusive"
                lo = hi = np.nan
            else:
                status = "positive" if lo > 0 else "negative" if hi < 0 else "inconclusive"
            frontier.append(
                dict(zip(IDS, key, strict=True)) | e | dict(simultaneous_lower=lo, simultaneous_upper=hi, status=status)
            )
    return h, pd.DataFrame(summary), pd.DataFrame(frontier)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["dev", "validation", "locked"], required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    c = json.loads(Path("configs/i1.json").read_text())
    seeds = list(range(c[args.split][0], c[args.split][1] + 1))
    inputs = [
        Path("configs/i1.json"),
        Path("studies/I1_information/DESIGN.md"),
        Path("scripts/run_information.py"),
        *sorted(Path("src").glob("*/*.py")),
    ]
    meta = dict(
        study=c["study"],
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
    start = time.monotonic()
    for i, key in enumerate(grid(c)):
        q, d, a, liquidity, r, p = key
        chunks = []
        for idx in range(0, len(seeds), 50):
            batch = seeds[idx : idx + 50]
            m, _, _ = simulate(
                Scenario("I1", adoption=a, dealer=liquidity),
                batch,
                steps=c["steps"],
                warmup=c["warmup"],
                priority=r,
                noise_scale=q,
                delay=d,
                placebo=p,
            )
            row = pd.DataFrame(m)
            for k, v in zip(IDS, key, strict=True):
                row[k] = v
            row["seed"] = batch
            chunks.append(row)
        cell = pd.concat(chunks, ignore_index=True)
        assert (
            np.isfinite(cell[["excess", "decision_rmse", "arrival_rmse", "decision_equity_bps", "cohort_excess"]])
            .all()
            .all()
            and cell.volume.sum() > 0
        )
        assert (cell.generated_qty == cell.delivered_qty + cell.pending_qty).all()
        assert (cell.generated_messages == cell.delivered_messages + cell.pending_messages).all()
        assert (cell.eval_decision_qty == cell.eval_delivered_qty + cell.pending_qty).all()
        assert (cell.focal_desired_qty == cell.eval_delivered_qty + cell.carry_in_qty).all()
        assert np.allclose(cell.decision_equity_bps, cell.latency_equity_bps + cell.arrival_equity_bps, atol=1e-10)
        cell.to_csv(args.out / "seed_metrics.csv", mode="a", header=i == 0, index=False)
        print(i + 1, "/ 104", key, "passed", flush=True)
    data = pd.read_csv(args.out / "seed_metrics.csv")
    if args.split == "locked":
        h, s, f = results(data, c)
        for name, frame in [("hypotheses", h), ("summary", s), ("frontier", f)]:
            frame.to_csv(args.out / (name + ".csv"), index=False)
    meta.update(
        status="complete",
        paths=len(data),
        cells=len(grid(c)),
        runtime_seconds=time.monotonic() - start,
        peak_rss_native=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        output_hashes={p.name: digest(p) for p in args.out.glob("*.csv")},
    )
    mf.write_text(json.dumps(meta, indent=2) + "\n")
    print("complete", len(data), meta["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
