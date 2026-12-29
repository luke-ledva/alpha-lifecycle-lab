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
st.caption("Development fixture, not a locked path. Other lifecycle studies are planned, not integrated results.")
