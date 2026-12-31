import pytest

from lifecycle.contracts import MetricSemantics, require_compatible


def test_native_evidence_contract():
    s = MetricSemantics("S", "auction ticks", "bp", "prior auction mark", "log signed markout")
    d = MetricSemantics("D", "receipt-clock ms", "bp", "midpoint", "simple signed markout")
    require_compatible(s, s)
    with pytest.raises(ValueError):
        require_compatible(s, d)
    with pytest.raises(ValueError):
        MetricSemantics("tradeable", "ticks", "bp", "mid", "return")


def test_i1_estimates_not_poolable():
    i1 = MetricSemantics("S", "auction ticks", "return fraction", "virtual 50/50", "causal simulated delivery")
    d1 = MetricSemantics("S", "auction ticks", "bp", "prior auction mark", "stale observation markout")
    a13 = MetricSemantics("D", "receipt-clock ms", "bp", "midpoint", "simple signed markout")
    require_compatible(i1, i1)
    for other in (d1, a13):
        with pytest.raises(ValueError):
            require_compatible(i1, other)
