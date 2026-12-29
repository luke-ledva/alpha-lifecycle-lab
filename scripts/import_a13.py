"""Read only fixed tracked public A13 aggregate blobs via explicit git commit, never data/."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import subprocess
from pathlib import Path

import pandas as pd

MARKOUT = "results/alpha_decay_development/markouts.csv"
PROTOCOL = "results/alpha_decay_development/protocol.json"


def export(repo, commit, out):
    revision = subprocess.check_output(["git", "-C", str(repo), "rev-parse", commit], text=True).strip()
    if len(revision) != 40:
        raise ValueError("unresolved commit")
    data = subprocess.check_output(["git", "-C", str(repo), "show", f"{revision}:{MARKOUT}"])
    protocol = subprocess.check_output(["git", "-C", str(repo), "show", f"{revision}:{PROTOCOL}"])
    if "development only" not in json.loads(protocol)["scope"]:
        raise ValueError("not A13 development evidence")
    frame = pd.read_csv(io.BytesIO(data))
    rows = frame[(frame.signal == "obi5") & (frame.horizon_s == 5)].copy()
    assert len(rows) == 18 and not rows.duplicated(["clock", "latency_ms"]).any()
    assert (rows.candidates - rows.omitted == rows.n).all()
    rows["evidence"] = "D"
    rows["clock_unit"] = "receipt-clock milliseconds"
    rows["metric_unit"] = "signed midpoint markout bp"
    rows["source"] = "order-book-alpha-research A13 aggregate"
    out.mkdir(parents=True, exist_ok=False)
    rows.to_csv(out / "markouts.csv", index=False)
    meta = dict(
        commit=revision,
        evidence="D",
        native_clock="receipt-clock milliseconds",
        source_paths=[MARKOUT, PROTOCOL],
        input_hashes={MARKOUT: hashlib.sha256(data).hexdigest(), PROTOCOL: hashlib.sha256(protocol).hexdigest()},
        output_sha256=hashlib.sha256((out / "markouts.csv").read_bytes()).hexdigest(),
        scope="previously observed four-hour chronological comparison, descriptive only; no raw data read",
    )
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("Exported", len(rows), "tracked public aggregate rows, evidence D")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    export(a.repo, a.commit, a.out)
