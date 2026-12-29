"""Evidence-labeled synthetic aging plots from archived D1 cells."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    s = pd.read_csv("results/d1_locked/summary.csv")
    base = s[(~s.placebo) & (s.phi == 0.8)]
    colors = {0: "#7c3aed", 0.5: "#d97706", 1: "#0f766e"}
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for a, g in base.groupby("adoption"):
        g = g.sort_values("delay")
        for axis, col, ylabel in [
            (ax[0, 0], "hold16", "Signed fixed-hold markout (bp)"),
            (ax[0, 1], "deadline16", "Signed fixed-deadline markout (bp)"),
            (ax[1, 0], "excess", "Focal marked excess (fraction)"),
        ]:
            axis.plot(g.delay, g[col], marker="o", color=colors[a], label=f"Adopt {a:g}")
            axis.fill_between(g.delay, g[col + "_lo"], g[col + "_hi"], color=colors[a], alpha=0.15)
            axis.set(xlabel="Age of observation (synthetic auctions)", ylabel=ylabel)
            axis.axhline(0, color="gray", lw=0.8)
        fixed = g[g.delay == 0].iloc[0]
        delays = g.delay.to_numpy()
        vals = np.array([fixed[f"fixed_path_hold16_lag{x}"] for x in delays])
        ax[1, 1].plot(delays, vals, marker="o", color=colors[a], label=f"Adopt {a:g}")
        ax[1, 1].set(xlabel="Diagnostic signal age (synthetic auctions)", ylabel="Unchanged d0-path markout (bp)")
    for axis in ax.flat:
        axis.legend(fontsize=8)
    fig.suptitle("D1: endogenous information aging and fixed-path diagnostic · phi .8 · 200 paired seeds/cell")
    out = Path("reports/figures/d1_aging.png")
    fig.savefig(out, dpi=160)
    plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for phi, g in s[(~s.placebo) & (s.adoption == 1)].groupby("phi"):
        ax[0].plot(g.delay, g.hold16, marker="o", label=f"phi {phi:g}")
        ax[1].plot(g.delay, g.excess, marker="o", label=f"phi {phi:g}")
    for axis, ylabel in zip(ax, ["Fixed hold markout (bp)", "Net marked excess (fraction)"], strict=True):
        axis.set(xlabel="Observation age (auction ticks)", ylabel=ylabel)
        axis.legend()
        axis.axhline(0, color="gray", lw=0.8)
    fig.suptitle("D1: latent persistence sensitivity at full adoption · synthetic only")
    fig.savefig("reports/figures/d1_persistence.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
