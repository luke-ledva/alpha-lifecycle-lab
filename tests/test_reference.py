import numpy as np
import pytest

from crowding.auction import clear
from crowding.ledger import Ledger
from crowding.market import Scenario, innovations, scenarios, simulate


def test_clear_brute_force():
    rng = np.random.default_rng(3)
    batch = 100
    n = 8
    prev = np.full(batch, 100, dtype=np.int64)
    bid = rng.integers(95, 106, (batch, n))
    ask = rng.integers(95, 106, (batch, n))
    bq = rng.integers(0, 5, (batch, n))
    aq = np.where(bq == 0, rng.integers(0, 5, (batch, n)), 0)
    result = clear(prev, bid, bq, ask, aq)
    for j in range(batch):
        candidates = set(bid[j, bq[j] > 0]) | set(ask[j, aq[j] > 0]) | {prev[j]}

        def rank(p, j=j):
            buy = bq[j, bid[j] >= p].sum()
            sell = aq[j, ask[j] <= p].sum()
            return (-min(buy, sell), abs(buy - sell), abs(p - prev[j]), p)

        best = min(candidates, key=rank)
        volume = -rank(best)[0]
        assert result.volume[j] == volume
        assert result.price[j] == (best if volume else prev[j])
        assert result.buys[j].sum() == result.sells[j].sum() == volume


def test_priority_and_partial():
    a = np.array([[101, 101, 98, 0]])
    b = np.array([[4, 4, 4, 0]])
    ask = np.array([[0, 0, 0, 99]])
    q = np.array([[0, 0, 0, 5]])
    f = clear(np.array([100]), a, b, ask, q)
    assert f.price[0] == 100 and f.volume[0] == 5
    assert f.buys.tolist() == [[4, 1, 0, 0]]


def test_self_cross_rejected():
    with pytest.raises(ValueError):
        clear(np.array([100]), np.array([[101]]), np.array([[1]]), np.array([[99]]), np.array([[1]]))


def test_no_trade_keeps_mark():
    f = clear(np.array([100]), np.array([[99, 0]]), np.array([[2, 0]]), np.array([[0, 101]]), np.array([[0, 2]]))
    assert f.volume[0] == 0 and f.price[0] == 100


def test_fixed_resources():
    a = Ledger.initialize(2, 1, False)
    b = Ledger.initialize(2, 4, False)
    c = Ledger.initialize(2, 1, True)
    for x in (b, c):
        assert np.array_equal(a.initial_cash, x.initial_cash)
        assert np.array_equal(a.initial_shares, x.initial_shares)
    assert np.array_equal(a.cash[:, 0], b.cash[:, 0])
    assert np.array_equal(a.shares[:, 0], b.shares[:, 0])
    assert np.array_equal(
        a.cash[:, 1:31] + a.shares[:, 1:31] * 10000, c.cash[:, 1:31] + c.shares[:, 1:31] * 10000 - c.debt[:, 1:31]
    )


def test_default_writeoff():
    a = Ledger.initialize(1, 1, True)
    a.bank += a.cash[:, 1]
    a.cash[:, 1] = 0
    a.shares[:, 59] += a.shares[:, 1]
    a.shares[:, 1] = 0
    called = np.zeros((1, 60), bool)
    called[:, 1] = True
    debt = a.debt[0, 1]
    _, bad = a.repay(called)
    assert bad[0, 1] == debt and a.debt[0, 1] == 0 and a.defaulted[0, 1] == 1


def test_rng_batch_invariance():
    assert np.array_equal(innovations([4, 5], 10, 1)[:, 1], innovations([5], 10, 1)[:, 0])


def test_endogenous_and_causal():
    cfg = Scenario("base")
    m, p = simulate(cfg, [4, 5], steps=190, warmup=20)
    _, shock = simulate(Scenario("shock", shock=-0.12), [4, 5], steps=190, warmup=20)
    assert np.array_equal(p["price"][:176], shock["price"][:176]) or np.array_equal(
        p["price"][: 175 + 1], shock["price"][: 175 + 1]
    )
    assert np.array_equal(p["fundamental"][:176], shock["fundamental"][:176])
    assert np.all(m["volume"] > 0)
    assert not np.array_equal(p["price"], p["fundamental"])


def test_repeat_and_seed_group():
    cfg = Scenario("base")
    a, p = simulate(cfg, [2, 3], steps=50, warmup=10)
    b, q = simulate(cfg, [3], steps=50, warmup=10)
    assert np.array_equal(p["price"][:, 1], q["price"][:, 0])
    assert a["excess"][1] == b["excess"][0]
    assert len(scenarios()) == 30 and len({s.name for s in scenarios()}) == 30
