import numpy as np
import pytest

from crowding.market import Scenario
from lifecycle.information_market import simulate
from lifecycle.priority_market import simulate as reference


@pytest.mark.parametrize("adoption,dealer", [(a, liquidity) for a in (0, 0.5, 1) for liquidity in (4, 12)])
@pytest.mark.parametrize("priority", ["first", "last", "random"])
def test_exact_reference(adoption, dealer, priority):
    cfg = Scenario("ref", adoption=adoption, dealer=dealer)
    old = reference(cfg, [3000], steps=75, trace=True, priority=priority)
    new = simulate(cfg, [3000], steps=75, trace=True, priority=priority)
    for a, b in zip(old, new, strict=True):
        for k, v in a.items():
            np.testing.assert_array_equal(v, b[k])


@pytest.mark.parametrize("delay", [0, 1, 2, 4])
def test_clock(delay):
    cfg = Scenario("test", adoption=1, dealer=4)
    m, p, _ = simulate(cfg, [3000], steps=90, trace=True, delay=delay, noise_scale=0.5)
    msg = p["messages"]
    np.testing.assert_array_equal(p["arrived"][delay:], msg[: 90 - delay])
    np.testing.assert_array_equal(p["arrival_id"], np.where(np.arange(90) >= delay, np.arange(90) - delay, -1))
    np.testing.assert_array_equal(p["arrival_observation"][delay:], p["observation"][: 90 - delay])
    assert np.isnan(p["arrival_observation"][:delay]).all()
    assert not p["ledger"][:delay, 0, [1, 3, 4, 5]].any()
    assert m["pending_messages"][0] == delay
    assert m["pending_qty"][0] == msg[90 - delay :, [1, 3]].sum()
    assert m["eval_decision_qty"][0] == m["eval_delivered_qty"][0] + m["pending_qty"][0]
    assert m["focal_desired_qty"][0] == m["eval_delivered_qty"][0] + m["carry_in_qty"][0]
    assert (
        sum(m[k][0] for k in ("no_arrival", "abstain", "collar", "fully_clipped", "partly_clipped", "eligible")) == 40
    )
    assert sum(m[k][0] for k in ("not_submitted", "zero_fill", "partial_fill", "full_fill")) == 40
    for t in range(delay, 90):
        bid, bq, ask, aq, mark = msg[t - delay]
        cash, shares, _ = p["initial_ledger"][0] if t == 0 else p["ledger"][t - 1, 0, 6:9]
        expected_b = min(bq, cash // max(1, bid + (bid + 9999) // 10000)) if 100 <= bid <= 1e6 else 0
        expected_a = min(aq, shares) if 100 <= ask <= 1e6 else 0
        np.testing.assert_array_equal(p["ledger"][t, 0, :4], [bid, expected_b, ask, expected_a])
        signed = p["ledger"][t, 0, 4] - p["ledger"][t, 0, 5]
        assert p["latency_cost"][t] + p["arrival_cost"][t] == signed * (p["price"][t + 1, 0] - mark)
    np.testing.assert_allclose(
        m["decision_fill_bps"], m["arrival_decision_bps"] + m["latency_decision_bps"], atol=1e-12
    )


def test_future_and_batch():
    cfg = Scenario("test", adoption=1)
    m, p, _ = simulate(cfg, [3000], steps=90, trace=True, delay=4)
    _, future, _ = simulate(cfg, [3000], steps=90, trace=True, delay=4, future_perturb=60)
    for k in ("messages", "arrived", "ledger", "observation", "truth", "price"):
        np.testing.assert_array_equal(p[k][:60], future[k][:60])
    batch, _, _ = simulate(cfg, [3001, 3000], steps=90, delay=4)
    for k, v in m.items():
        np.testing.assert_allclose(v[0], batch[k][1], equal_nan=True, atol=1e-12)
    _, other, _ = simulate(cfg, [3000], steps=90, trace=True, delay=0, noise_scale=2, placebo="all")
    np.testing.assert_array_equal(p["truth"], other["truth"])
    np.testing.assert_array_equal(p["fundamental"], other["fundamental"])
