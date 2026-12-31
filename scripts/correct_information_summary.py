"""Post-lock schema repair only; never simulate or overwrite the first attempt."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=Path("results/i1_locked"))
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    meta = json.loads((a.source / "manifest.json").read_text())
    for name, h in meta["output_hashes"].items():
        assert digest(a.source / name) == h
    d = pd.read_csv(a.source / "seed_metrics.csv")
    keys = ["noise_scale", "delay", "adoption", "dealer", "priority", "placebo"]
    cols = d.columns.difference(keys + ["seed"])
    n = len(meta["seeds"])
    c = meta["config"]
    draws = np.random.default_rng(c["bootstrap_seed"]).integers(0, n, (c["bootstrap_draws"], n))
    rows = []
    for key, g in d.groupby(keys):
        row = dict(zip(keys, key, strict=True))
        for col in cols:
            x = g.sort_values("seed")[col].to_numpy()
            count = np.isfinite(x).sum()
            row[col] = np.nanmean(x) if count else np.nan
            row[col + "_finite_n"] = count
            if (
                col
                in ("excess", "focal_drawdown", "decision_rmse", "arrival_rmse", "decision_equity_bps", "cohort_excess")
                and count == n
            ):
                row[col + "_lo"], row[col + "_hi"] = np.quantile(x[draws].mean(axis=1), [0.025, 0.975])
        row["worst5_mean"] = np.sort(g.excess.to_numpy())[: int(np.ceil(0.05 * n))].mean()
        rows.append(row)
    s = pd.DataFrame(rows)
    original = pd.read_csv(a.source / "summary.csv")
    # Every preexisting metric mean and interval must be unchanged.
    for col in s.columns.intersection(original.columns):
        if col in keys:
            assert s[col].equals(original[col])
        else:
            np.testing.assert_allclose(s[col], original[col], atol=1e-10, equal_nan=True)
    s.to_csv(a.out / "summary.csv", index=False)
    (a.out / "manifest.json").write_text(
        json.dumps(
            dict(
                study="I1_information",
                status="schema_correction_only",
                source_manifest_sha256=digest(a.source / "manifest.json"),
                source_seed_sha256=digest(a.source / "seed_metrics.csv"),
                source_summary_sha256=digest(a.source / "summary.csv"),
                correction_script_sha256=digest(Path(__file__)),
                output_sha256=digest(a.out / "summary.csv"),
                paths=len(d),
            ),
            indent=2,
        )
        + "\n"
    )
    print("Schema repair complete; means unchanged, finite path counts separately named.")


if __name__ == "__main__":
    main()
