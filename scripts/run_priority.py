"""Run a registered independent priority split; preserve unique directories and hashes."""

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
from lifecycle.priority_market import simulate


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def contrast(data, config):
    seed_list = sorted(data.seed.unique())
    rng = np.random.default_rng(config["bootstrap_seed"])
    draws = rng.integers(0, len(seed_list), (config["bootstrap_draws"], len(seed_list)))

    def diff(dealer, mode, metric):
        def values(adopt):
            return (
                data[(data.dealer == dealer) & (data.priority == mode) & (data.adoption == adopt)]
                .sort_values("seed")[metric]
                .to_numpy()
            )

        return values(1) - values(0)

    rows = []
    for d in config["dealers"]:
        first, random, last = (diff(d, m, "excess") for m in ["first", "random", "last"])
        estimates = {
            "P1": first - random,
            "P2": first - last,
            "P3": diff(d, "random", "cohort_excess"),
            "P4": diff(d, "random", "focal_peer_gap"),
            "P5": diff(d, "random", "shortfall_equity_bps"),
        }
        for h, x in estimates.items():
            lo, hi = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
            p = float(ttest_1samp(x, 0).pvalue) if (d == 4 and np.ptp(x) > 0) else np.nan
            rows.append(
                dict(
                    hypothesis=h,
                    dealer=d,
                    mean=x.mean(),
                    lower=lo,
                    upper=hi,
                    mcse=x.std(ddof=1) / np.sqrt(len(x)),
                    p=p,
                    holm=np.nan,
                    n=len(x),
                )
            )
    df = pd.DataFrame(rows)
    sec = df.index[(df.dealer == 4) & (df.hypothesis != "P1")]
    ordered = sec[np.argsort(df.loc[sec, "p"].fillna(1).to_numpy())]
    running = 0.0
    for i, j in enumerate(ordered):
        p = df.loc[j, "p"]
        running = max(running, min(1.0, (len(ordered) - i) * (p if np.isfinite(p) else 1.0)))
        if np.isfinite(p):
            df.loc[j, "holm"] = running
    return df, draws


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", required=True, choices=["dev", "validation", "locked"])
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    config = json.loads(Path("configs/p1.json").read_text())
    seeds = list(range(config[a.split][0], config[a.split][1] + 1))
    source = [Path("configs/p1.json"), Path("studies/P1_priority/DESIGN.md"), Path(__file__)]
    source += sorted(Path("src").glob("*/*.py"))
    fingerprint = {str(f.relative_to(Path.cwd())) if f.is_absolute() else str(f): digest(f) for f in source}
    meta = dict(
        study="P1_priority",
        evidence="S",
        split=a.split,
        seeds=seeds,
        config=config,
        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        input_hashes=fingerprint,
        python=platform.python_version(),
        platform=platform.platform(),
        numpy=np.__version__,
        pandas=pd.__version__,
        status="running",
    )
    manifest = a.out / "manifest.json"
    manifest.write_text(json.dumps(meta, indent=2) + "\n")
    began = time.monotonic()
    data = []
    for adoption, dealer, mode in product(config["adoption"], config["dealers"], config["priority"]):
        rows, agentrows = [], []
        for start in range(0, len(seeds), 50):
            batch = seeds[start : start + 50]
            m, _, acc = simulate(
                Scenario("P1", adoption=adoption, dealer=dealer),
                batch,
                steps=config["steps"],
                warmup=config["warmup"],
                priority=mode,
            )
            block = pd.DataFrame(m)
            block["seed"] = batch
            block["adoption"], block["dealer"], block["priority"] = adoption, dealer, mode
            rows.append(block)
            agents = pd.DataFrame({k: v.ravel() for k, v in acc.items()})
            agents["seed"] = np.repeat(batch, 31)
            agents["agent"] = np.tile(np.arange(31), len(batch))
            agents["adoption"], agents["dealer"], agents["priority"] = adoption, dealer, mode
            agentrows.append(agents)
        row = pd.concat(rows, ignore_index=True)
        ac = pd.concat(agentrows, ignore_index=True)
        if not np.isfinite(row[["excess", "cohort_excess", "peer_excess", "shortfall_equity_bps"]]).all().all():
            raise ValueError("nonfinite primary data")
        if row.volume.sum() <= 0 or (ac.filled > ac.submitted).any() or (ac.submitted > ac.desired).any():
            raise ValueError("no aggregate trading or invalid order quantities")
        data.append(row)
        pd.concat(data, ignore_index=True).to_csv(a.out / "seed_metrics.csv", index=False)
        # Write account batches incrementally instead of concatenating all after every cell.
        ac.to_csv(a.out / "account_metrics.csv", index=False, mode="a", header=len(data) == 1)
        print(adoption, dealer, mode, "passed", flush=True)
    df = pd.concat(data, ignore_index=True)
    h, draws = contrast(df, config)
    h.to_csv(a.out / "hypotheses.csv", index=False)
    summaries = []
    for (adopt, dealer, mode), g in df.groupby(["adoption", "dealer", "priority"]):
        row = dict(adoption=adopt, dealer=dealer, priority=mode, n=len(g))
        for col in (
            "excess",
            "cohort_excess",
            "weighted_cohort_excess",
            "peer_excess",
            "focal_peer_gap",
            "shortfall_equity_bps",
            "focal_tied_sides",
            "focal_tied_submitted",
            "focal_tied_filled",
            "focal_tied_underfilled",
            "focal_fill_qty",
            "focal_desired_qty",
            "focal_submitted_qty",
            "focal_fees",
            "volume",
            "mispricing",
            "volatility",
            "common_excess",
            "diverse_excess",
            "focal_drawdown",
        ):
            x = g.sort_values("seed")[col].to_numpy()
            row[col] = float(np.nanmean(x)) if np.isfinite(x).any() else np.nan
            row[col + "_n"] = int(np.isfinite(x).sum())
            if np.isfinite(x).all():
                row[col + "_lo"], row[col + "_hi"] = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        summaries.append(row)
    pd.DataFrame(summaries).to_csv(a.out / "summary.csv", index=False)
    meta.update(
        status="complete",
        paths=len(df),
        account_rows=len(df) * 31,
        runtime_seconds=time.monotonic() - began,
        peak_rss_native=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        output_hashes={x.name: digest(x) for x in a.out.glob("*.csv")},
    )
    manifest.write_text(json.dumps(meta, indent=2) + "\n")
    print("complete", len(df), "paths", meta["runtime_seconds"], "seconds", flush=True)


if __name__ == "__main__":
    main()
