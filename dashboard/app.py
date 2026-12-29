"""Evidence-labeled offline dashboard of P1 locked results and dev fixture."""

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Alpha Lifecycle Lab", layout="wide")
st.title("Alpha Lifecycle Lab")
st.caption("S · synthetic mechanism study. Auction ticks are not real time; no tradeable alpha claims.")
st.subheader("P1 · Who captures crowded alpha?")
st.image(str(ROOT / "reports/figures/priority_interaction.png"))
st.image(str(ROOT / "reports/figures/distribution.png"))
summary = pd.read_csv(ROOT / "results/p1_locked/summary.csv")
adoption = st.selectbox("Assigned adoption", [0.0, 0.5, 1.0])
dealer = st.selectbox("Dealer quantity cap", [4, 12])
priority = st.selectbox("Tie priority", ["first", "last", "random"])
r = summary[(summary.adoption == adoption) & (summary.dealer == dealer) & (summary.priority == priority)].iloc[0]
a, b, c = st.columns(3)
a.metric("Focal mean excess", f"{r.excess:.2%}")
b.metric("All informed mean excess", f"{r.cohort_excess:.2%}")
c.metric("Focal mean shortfall", f"{r.shortfall_equity_bps:.0f} bp")
st.dataframe(r.to_frame("Value"))
st.dataframe(pd.read_csv(ROOT / "results/p1_locked/hypotheses.csv"), hide_index=True)
st.caption("Dealer cap 4 is registered inference. Cap 12 is descriptive. Rank operates only at the exchange boundary.")
st.subheader("Development trace · seed 1000, adoption 1, dealer 4")
with np.load(ROOT / f"results/demo/{priority}.npz") as f:
    step = st.slider("Auction", 1, len(f["ledger"]), 50)
    ranks = np.argsort(f["rank_order"][step - 1])
    x = pd.DataFrame(
        f["ledger"][step - 1],
        columns=[
            "bid_cents",
            "bid_qty",
            "ask_cents",
            "ask_qty",
            "buy",
            "sell",
            "cash_cents",
            "shares",
            "debt_cents",
            "repay_cents",
            "writeoff_cents",
        ],
    )
    x["priority_rank"] = ranks.astype(int)
    x.index.name = "Economic ID"
    st.write(f"Clearing price: {f['price'][step,0]/100:.2f} synthetic dollars")
    st.dataframe(x)
    st.line_chart(pd.DataFrame({"price": f["price"][:, 0] / 100, "fundamental": f["fundamental"][:, 0] / 100}))
st.caption("Development fixture, not a locked path. Other study evidence is displayed separately below.")

st.subheader("D1 · Information aging (S)")
st.caption(
    "Synthetic stale observations change endogenous price paths. Not simulated arrival delay or actual milliseconds."
)
st.image(str(ROOT / "reports/figures/d1_aging.png"))
st.image(str(ROOT / "reports/figures/d1_persistence.png"))
st.dataframe(pd.read_csv(ROOT / "results/d1_locked/hypotheses.csv"), hide_index=True)
decay = pd.read_csv(ROOT / "results/d1_locked/summary.csv")
phi = st.selectbox("Latent persistence phi", [0.2, 0.5, 0.8, 0.95])
adopt_d = st.selectbox("D1 adoption", [0.0, 0.5, 1.0])
q = decay[(~decay.placebo) & (decay.phi == phi) & (decay.adoption == adopt_d)].set_index("delay")
st.line_chart(q[["hold16", "deadline16"]])
st.caption("Signed log markout in bp on common 269-decision cohort; fixed deadline shortens exposure.")
st.dataframe(pd.read_csv(ROOT / "results/d1_locked/half_life.csv"), hide_index=True)
st.subheader("A13 · Order-book research (D, exploratory recorded BTC/USD replay)")
st.caption(
    "Separate clock and markout definition; public development aggregate from 08abe5e, not fresh confirmation. "
    "Do not pool with synthetic D1."
)
a13 = pd.read_csv(ROOT / "results/a13_aggregate/markouts.csv")
st.line_chart(a13.pivot(index="latency_ms", columns="clock", values="mean_bps"))
st.dataframe(a13[["clock", "latency_ms", "n", "omitted", "mean_bps", "mean_ci"]], hide_index=True)
