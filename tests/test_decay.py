import numpy as np
import pytest

from crowding.market import Scenario
from lifecycle.decay_market import simulate
from lifecycle.markout import markout
from lifecycle.priority_market import simulate as priority


def test_no_lag_exact():
    cfg = Scenario("d0", adoption=1)
    a, p, x = priority(cfg, [2000, 2001], steps=60, warmup=20, priority="random")
    b, q, y = simulate(cfg, [2000, 2001], steps=60, warmup=20)
    for k in a:
        np.testing.assert_allclose(a[k], b[k], rtol=0, atol=1e-12, equal_nan=True)
    for k in p:
        np.testing.assert_array_equal(p[k], q[k])
    for k in x:
        np.testing.assert_allclose(x[k], y[k], equal_nan=True)


def test_signal_aging_preserves_economic_ids_and_fundamentals():
    cfg = Scenario("d", adoption=0.5)
    _, d0, _ = simulate(cfg, [2000], steps=60, warmup=20, delay=0)
    _, d4, _ = simulate(cfg, [2000], steps=60, warmup=20, delay=4)
    assert np.array_equal(d0["fundamental"], d4["fundamental"])
    assert np.array_equal(d0["fresh_signal"], d4["fresh_signal"])
    assert np.array_equal(d4["used_signal"][4:], d0["fresh_signal"][:-4])
    assert not np.any(d4["used_signal"][:4])
    _, d8, _ = simulate(cfg, [2000], steps=60, warmup=20, delay=8)
    # First four orders have zero informed signal in both runs.
    assert np.array_equal(d4["price"][:5], d8["price"][:5])


def test_markout_clock():
    price = np.array([[100.0], [105.0], [110.0], [120.0]])
    signal = np.array([[1.0], [-1.0], [1.0]])
    np.testing.assert_allclose(markout(price, signal, 0, 2, 1), 1e4 * (np.log(105 / 100) - np.log(110 / 105)) / 2)
    np.testing.assert_allclose(markout(price, signal, 0, 2, 2), 1e4 * (np.log(110 / 100) - np.log(120 / 105)) / 2)
    with pytest.raises(ValueError):
        markout(price, signal, 0, 2, 3)
