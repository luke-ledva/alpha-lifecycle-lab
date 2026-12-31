"""Discrete tested frontier; no interpolation or real-time conversion."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path("reports/figures")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    f = pd.read_csv("results/i1_locked/frontier.csv")
    fig, axes = plt.subplots(3, 2, figsize=(10, 10), layout="constrained")
    bound = abs(f["mean"]).max() * 100
    for a, adopt in enumerate([0, 0.5, 1]):
        for j, dealer in enumerate([4, 12]):
            ax = axes[a, j]
            g = f[(f.adoption == adopt) & (f.dealer == dealer)]
            mean = g.pivot(index="noise_scale", columns="delay", values="mean") * 100
            im = ax.imshow(mean, cmap="RdBu", vmin=-bound, vmax=bound, aspect="auto")
            for y, q in enumerate(mean.index):
                for x, d in enumerate(mean.columns):
                    row = g[(g.noise_scale == q) & (g.delay == d)].iloc[0]
                    mark = {"reference": "R", "positive": "+", "negative": "−", "inconclusive": "?"}[row.status]
                    ax.text(
                        x,
                        y,
                        f"{row['mean']*100:+.2f}\n{mark}",
                        ha="center",
                        va="center",
                        fontsize=9,
                        color="white" if abs(row["mean"] * 100) > 0.65 * bound else "black",
                    )
            ax.set_xticks(range(4), mean.columns)
            ax.set_yticks(range(4), mean.index)
            ax.set_title(f"Adoption {adopt:.0%} · dealer cap {dealer}")
            ax.set_xlabel("Delivery delay (auction ticks)")
            ax.set_ylabel("Noise multiplier")
    fig.colorbar(im, ax=axes.ravel().tolist(), label="Excess-return difference (percentage points)")
    fig.suptitle(
        "I1 · Synthetic information-delivery frontier\nR reference · +/− simultaneous evidence · ? inconclusive"
    )
    fig.savefig(ROOT / "i1_frontier.png", dpi=160)
    plt.close(fig)
    s = pd.read_csv("results/i1_summary_corrected/summary.csv")
    g = s[(s.adoption == 1) & (s.dealer == 4) & (s.priority == "random") & (s.placebo == "none")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), layout="constrained")
    for q in (0.5, 1, 1.5, 2):
        z = g[g.noise_scale == q].sort_values("delay")
        axes[0].plot(z.delay, z.excess * 100, "o-", label=f"q={q:g}")
        axes[1].plot(z.delay, z.arrival_rmse, "o-")
        axes[2].plot(z.delay, z.decision_equity_bps, "o-")
    for ax, title, label in zip(
        axes,
        ["Marked excess", "Arrival signal RMSE", "Decision-to-fill cost"],
        ["Return (%)", "State units", "bp of warmup equity"],
        strict=True,
    ):
        ax.set(title=title, xlabel="Delivery delay (ticks)", ylabel=label, xticks=[0, 1, 2, 4])
        ax.grid(alpha=0.2)
    axes[0].legend()
    fig.suptitle("I1 · Mechanism diagnostics, 100% adoption, dealer cap 4 (synthetic)")
    fig.savefig(ROOT / "i1_mechanism.png", dpi=160)
    plt.close(fig)
    h = pd.read_csv("results/i1_locked/hypotheses.csv")
    fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
    m = h["mean"].to_numpy() * 100
    ax.errorbar(m, np.arange(len(h)), xerr=np.vstack([m - h.lower * 100, h.upper * 100 - m]), fmt="o", capsize=4)
    ax.axvline(0, c="gray", ls="--")
    ax.set(
        yticks=np.arange(len(h)),
        yticklabels=h.hypothesis,
        xlabel="Paired excess-return difference (percentage points)",
        title="I1 · Registered contrasts, pointwise 95% paired bootstrap",
    )
    ax.invert_yaxis()
    fig.savefig(ROOT / "i1_contrasts.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
