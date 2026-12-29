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
