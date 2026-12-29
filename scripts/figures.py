"""Figures from immutable P1 synthetic outputs."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    s = pd.read_csv("results/p1_locked/summary.csv")
    a = pd.read_csv("results/p1_locked/account_metrics.csv")
    h = pd.read_csv("results/p1_locked/hypotheses.csv")
    out = Path("reports/figures")
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
    colors = {"first": "#2563eb", "last": "#d97706", "random": "#0f766e"}
    fig, ax = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    for j, d in enumerate([4, 12]):
        for mode, g in s[s.dealer == d].groupby("priority"):
            g = g.sort_values("adoption")
            for i, metric in enumerate(["excess", "cohort_excess"]):
                y = g[metric] * 100
                ax[i, j].errorbar(
                    g.adoption * 100,
                    y,
                    yerr=np.stack([y - g[metric + "_lo"] * 100, g[metric + "_hi"] * 100 - y]),
                    color=colors[mode],
                    marker="o",
                    label=mode,
                )
        for i in range(2):
            ax[i, j].set(
                xlabel="Assigned common-signal adoption (%)",
                ylabel=["Focal excess (%)", "All informed cohort excess (%)"][i],
                title=f"Dealer quantity cap {d}",
            )
            ax[i, j].axhline(0, color="gray", lw=0.8)
            ax[i, j].legend()
    fig.suptitle("Execution rank and crowding · 200 new seeds/cell · pointwise 95% intervals")
    fig.savefig(out / "priority_interaction.png", dpi=160)
    plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.7), layout="constrained")
    # Per-path focal and peer means, not pooled accounts as independent trials.
    g = a[(a.dealer == 4) & (a.adoption == 1)]
    for j, mode in enumerate(["first", "last", "random"]):
        gm = g[g.priority == mode].groupby(["seed", "agent"]).excess.mean().unstack()
        vals = [gm[0] * 100, gm.drop(columns=0).mean(axis=1) * 100]
        ax[0].boxplot(
            vals,
            positions=[j * 3, j * 3 + 1],
            widths=0.65,
            showfliers=True,
            boxprops={"color": colors[mode]},
            medianprops={"color": colors[mode]},
        )
    ax[0].set_xticks([0.5, 3.5, 6.5], ["First", "Last", "Random"])
    ax[0].set(ylabel="Excess return (%)", title="Focal (left) vs peer mean (right) per seed")
    ax[0].axhline(0, color="gray", lw=0.8)
    g = h[(h.dealer == 4) & (h.hypothesis != "P5")].sort_values("hypothesis")
    ax[1].errorbar(
        g["mean"] * 100,
        np.arange(len(g)),
        xerr=np.stack([(g["mean"] - g.lower) * 100, (g.upper - g["mean"]) * 100]),
        fmt="o",
        color="#2563eb",
    )
    ax[1].axvline(0, color="gray", lw=0.8)
    ax[1].set_yticks(
        np.arange(len(g)),
        ["P1 first−random interaction", "P2 first−last interaction", "P3 cohort high−low", "P4 focal gap high−low"],
    )
    ax[1].set(xlabel="Paired effect (percentage points)", title="Registered contrasts (P5 in bp separately)")
    fig.suptitle("Synthetic distribution and paired effects · shallow dealer liquidity")
    fig.savefig(out / "distribution.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
