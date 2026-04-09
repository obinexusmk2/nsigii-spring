"""
nsigii_spring.model
===================
SpringModel — Hooke's law spring with nonlinear extension limit.

F = k × x     (linear regime, x ≤ elastic_limit)
F = ∞          (plastic regime, x > elastic_limit → spring breaks)

In NSIGII terms:
  k = spring constant (system rigidity)
  x = deviation / uncertainty in a message
  elastic_limit = maximum tolerable deviation before rejection
"""

from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto
import math
import logging

logger = logging.getLogger("nsigii.spring.model")


class SpringState(Enum):
    """State of the spring after applying a force."""
    NEUTRAL  = auto()   # x = 0, no tension
    ELASTIC  = auto()   # 0 < x ≤ elastic_limit, recoverable
    YIELDING = auto()   # x approaching elastic_limit
    BROKEN   = auto()   # x > elastic_limit, message rejected


@dataclass
class SpringModel:
    """
    A spring model used to verify message integrity.

    Attributes
    ----------
    k             : Spring constant (stiffness, > 0).
    elastic_limit : Maximum displacement before the spring breaks.
    yield_ratio   : Fraction of elastic_limit at which YIELDING begins (default 0.8).
    """
    k             : float = 1.0
    elastic_limit : float = 10.0
    yield_ratio   : float = 0.8

    def __post_init__(self):
        if self.k <= 0:
            raise ValueError(f"Spring constant k must be > 0, got {self.k}")
        if self.elastic_limit <= 0:
            raise ValueError(f"elastic_limit must be > 0, got {self.elastic_limit}")

    def force(self, x: float) -> float:
        """Compute spring force for displacement x (Hooke's law)."""
        return self.k * x

    def classify(self, x: float) -> SpringState:
        """Classify the spring state for a given displacement x."""
        x = abs(x)
        if x == 0:
            return SpringState.NEUTRAL
        if x > self.elastic_limit:
            return SpringState.BROKEN
        if x > self.elastic_limit * self.yield_ratio:
            return SpringState.YIELDING
        return SpringState.ELASTIC

    def potential_energy(self, x: float) -> float:
        """Elastic potential energy: U = 0.5 × k × x²"""
        return 0.5 * self.k * (x ** 2)

    def is_intact(self, x: float) -> bool:
        return self.classify(x) != SpringState.BROKEN

    def __repr__(self) -> str:
        return (
            f"<SpringModel k={self.k} "
            f"elastic_limit={self.elastic_limit} "
            f"yield_ratio={self.yield_ratio}>"
        )
