"""Minimal explicit evidence/clock compatibility checks; no automatic pooling."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricSemantics:
    evidence: str
    clock: str
    unit: str
    benchmark: str
    estimand: str

    def __post_init__(self) -> None:
        if self.evidence not in {"S", "D", "H", "P", "U"} or not all(
            (self.clock, self.unit, self.benchmark, self.estimand)
        ):
            raise ValueError("invalid evidence/units contract")


def require_compatible(left: MetricSemantics, right: MetricSemantics) -> None:
    if left != right:
        raise ValueError("incompatible evidence, native clock, unit, benchmark or estimand; display separately")
