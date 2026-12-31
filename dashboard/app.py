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

st.subheader("I1 · Better information versus faster delivery (S)")
st.caption(
    "Synthetic auction ticks. Delivery preserves the original order limit and size; D1 instead ages observations "
    "before forming a new order. Neither estimates actual trading latency."
)
st.image(str(ROOT / "reports/figures/i1_frontier.png"))
st.image(str(ROOT / "reports/figures/i1_mechanism.png"))
st.dataframe(pd.read_csv(ROOT / "results/i1_locked/hypotheses.csv"), hide_index=True)
i1 = pd.read_csv(ROOT / "results/i1_summary_corrected/summary.csv")
frontier = pd.read_csv(ROOT / "results/i1_locked/frontier.csv")
i_adopt = st.selectbox("I1 adoption", [0.0, 0.5, 1.0], index=2)
i_dealer = st.selectbox("I1 dealer cap", [4, 12])
i_q = st.selectbox("I1 noise multiplier", [0.5, 1.0, 1.5, 2.0])
i_delay = st.selectbox("I1 delivery delay (ticks)", [0, 1, 2, 4])
cell = i1[
    (i1.adoption == i_adopt)
    & (i1.dealer == i_dealer)
    & (i1.noise_scale == i_q)
    & (i1.delay == i_delay)
    & (i1.priority == "random")
    & (i1.placebo == "none")
].iloc[0]
fc = frontier[(frontier.adoption == i_adopt) & (frontier.dealer == i_dealer)]
st.dataframe(
    fc[["noise_scale", "delay", "mean", "lower", "upper", "simultaneous_lower", "simultaneous_upper", "status"]],
    hide_index=True,
)
a, b, c = st.columns(3)
a.metric("Mean excess", f"{cell.excess:.2%}")
b.metric("Arrival RMSE", f"{cell.arrival_rmse:.5f}")
c.metric("Decision-to-fill cost", f"{cell.decision_equity_bps:.2f} bp")
st.dataframe(cell.to_frame("Cell mean / count"))
st.caption("Registered profiles A=(1.5,0), B=(0.5,2), adoption 1, dealer cap 4. Including rank and placebo checks.")
profiles = i1[
    (i1.adoption == 1)
    & (i1.dealer == 4)
    & (((i1.noise_scale == 1.5) & (i1.delay == 0)) | ((i1.noise_scale == 0.5) & (i1.delay == 2)))
]
st.dataframe(
    profiles[
        [
            "noise_scale",
            "delay",
            "priority",
            "placebo",
            "excess",
            "excess_lo",
            "excess_hi",
            "decision_rmse",
            "arrival_rmse",
            "focal_fill_qty",
            "focal_turnover",
            "decision_equity_bps",
        ]
    ],
    hide_index=True,
)
st.caption("Development trace · seed 3000, adoption 1, dealer cap 4, noise multiplier .5.")
trace_delay = st.selectbox("Trace delay (ticks)", [0, 2, 4])
with np.load(ROOT / f"results/i1_demo/delay{trace_delay}.npz") as tr:
    tick = st.slider("I1 auction tick", 0, len(tr["messages"]) - 1, 50)
    arrival = int(tr["arrival_id"][tick])
    msgcols = ["bid_cents", "buy_qty", "ask_cents", "sell_qty", "decision_mark_cents"]
    st.write(
        f"Decision {tick} scheduled {tick+trace_delay}; delivered decision {arrival if arrival>=0 else 'none'}; "
        f"expiry after auction {tick}."
    )
    st.dataframe(
        pd.DataFrame([tr["messages"][tick], tr["arrived"][tick]], columns=msgcols, index=["generated", "delivered"])
    )
    st.write(
        "Reserved and filled",
        pd.DataFrame(
            [tr["ledger"][tick, 0, :6]],
            columns=["bid_cents", "buy_reserved", "ask_cents", "sell_reserved", "buy_fill", "sell_fill"],
        ),
    )
    st.write(f"Latency leg: {tr['latency_cost'][tick]:.0f} cents; arrival leg: {tr['arrival_cost'][tick]:.0f} cents.")
