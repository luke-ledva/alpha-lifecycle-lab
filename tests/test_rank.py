import numpy as np
import pytest

from crowding.auction import clear
from crowding.market import Scenario
from crowding.market import simulate as reference
from lifecycle.priority_market import simulate
from lifecycle.rank import rank_orders, ranked_clear, tied_sides


def test_rank():
    r = rank_orders([1000, 1001], 20, 60, "random")
    assert np.array_equal(r[:, 1], rank_orders([1001], 20, 60, "random")[:, 0])
    assert np.all(np.sort(r, axis=2) == np.arange(60))
    assert np.array_equal(rank_orders([1000], 2, 60, "last")[0, 0], np.r_[np.arange(1, 60), 0])
    with pytest.raises(ValueError):
        rank_orders([1000], 2, 60, "unknown")


def test_priority_partial_and_price():
    p = np.array([100])
    bid = np.array([[101, 101, 102, 0]])
    bq = np.array([[4, 4, 2, 0]])
    ask = np.array([[0, 0, 0, 99]])
    aq = np.array([[0, 0, 0, 5]])
    a = clear(p, bid, bq, ask, aq)
    b = ranked_clear(p, bid, bq, ask, aq, np.array([[1, 2, 3, 0]]))
    assert a.buys.tolist() == [[3, 0, 2, 0]]
    assert b.buys.tolist() == [[0, 3, 2, 0]]
    assert np.array_equal(a.price, b.price) and np.array_equal(a.volume, b.volume)
    with pytest.raises(ValueError):
        ranked_clear(p, bid, bq, ask, aq, np.array([[1, 1, 3, 0]]))


def test_exchangeable_and_ties():
    seeds = list(range(10000, 12000))
    order = rank_orders(seeds, 1, 4, "random")[0]
    p = np.full(len(seeds), 100)
    bid = np.broadcast_to([101, 101, 101, 0], (len(seeds), 4))
    bq = np.broadcast_to([1, 1, 1, 0], bid.shape)
    ask = np.broadcast_to([0, 0, 0, 99], bid.shape)
    aq = np.broadcast_to([0, 0, 0, 1], bid.shape)
    f = ranked_clear(p, bid, bq, ask, aq, order)
    assert np.all(abs(f.buys[:, :3].mean(axis=0) - 1 / 3) < 0.04)
    assert tied_sides(bid[:1], bq[:1] > 0).tolist() == [[True, True, True, False]]


def test_reference_exact_and_identity():
    cfg = Scenario("reference", adoption=1)
    a, p = reference(cfg, [1000], trace=True)
    b, q, acc = simulate(cfg, [1000], trace=True)
    for key in a:
        np.testing.assert_allclose(a[key], b[key], rtol=0, atol=1e-12, equal_nan=True)
    for key in p:
        np.testing.assert_array_equal(p[key], q[key])
    np.testing.assert_array_equal(b["excess"], acc["excess"][:, 0])
    np.testing.assert_allclose(b["shortfall_equity_bps"], acc["shortfall_bps"][:, 0])
    _, r, _ = simulate(cfg, [1000], trace=True, priority="random")
    _, last, _ = simulate(cfg, [1000], trace=True, priority="last")
    assert np.array_equal(p["fundamental"], r["fundamental"])
    # At t0 order decisions are identical before priority-induced wealth feedback.
    for x in (r, last):
        assert np.array_equal(p["ledger"][0, :, :4], x["ledger"][0, :, :4])


def test_batch_equivalence():
    c = Scenario("test", adoption=0.5)
    a, p, x = simulate(c, [1000, 1001], steps=60, warmup=10, priority="random")
    b, q, y = simulate(c, [1001], steps=60, warmup=10, priority="random")
    assert np.array_equal(p["price"][:, 1], q["price"][:, 0])
    for k in a:
        np.testing.assert_allclose(a[k][1], b[k][0], equal_nan=True)
    for k in x:
        np.testing.assert_allclose(x[k][1], y[k][0], equal_nan=True)


@pytest.mark.parametrize("adoption", [0, 0.5, 1])
@pytest.mark.parametrize("dealer", [4, 12])
def test_reference_grid(adoption, dealer):
    cfg = Scenario("fixture", adoption=adoption, dealer=dealer)
    a, p = reference(cfg, [1000, 1001], steps=60, warmup=10)
    b, q, _ = simulate(cfg, [1000, 1001], steps=60, warmup=10)
    for key in a:
        np.testing.assert_allclose(a[key], b[key], rtol=0, atol=1e-12, equal_nan=True)
    for key in p:
        np.testing.assert_array_equal(p[key], q[key])
