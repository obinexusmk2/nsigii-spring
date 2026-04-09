"""
nsigii_spring.stress
====================
MessageStress — computes the stress (displacement x) of an Intent payload.

Stress is a measure of uncertainty, inconsistency, or deviation in
a message. A perfectly consistent message has x = 0. Contradictions,
missing fields, or unverified flags increase x.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List
import logging

from nsigii_core.types import Intent

logger = logging.getLogger("nsigii.spring.stress")


@dataclass
class StressReport:
    """Report from a MessageStress computation."""
    intent       : Intent
    displacement : float         # computed x value
    factors      : List[str]     # reasons contributing to stress
    max_stress   : float = 10.0  # reference elastic_limit

    @property
    def normalised(self) -> float:
        """Displacement as a fraction of max_stress (0.0–1.0+)."""
        return self.displacement / self.max_stress if self.max_stress else 0.0

    def __repr__(self) -> str:
        return (
            f"<StressReport action={self.intent.action!r} "
            f"x={self.displacement:.3f} "
            f"factors={self.factors}>"
        )


class MessageStress:
    """
    Computes the spring displacement (stress) of an NSIGII Intent.

    Stress sources:
    - intent.verified == False             → +3.0 (unverified)
    - intent.payload is empty              → +1.0 (no data)
    - intent.action is very short (<5 ch)  → +1.5 (vague action)
    - Custom stress rules added via add_rule()
    """

    def __init__(self, elastic_limit: float = 10.0):
        self._elastic_limit = elastic_limit
        self._rules: list = []   # list of (name, fn: Intent → float)
        # Default built-in rules
        self._add_default_rules()

    def _add_default_rules(self):
        self._rules.append((
            "unverified intent",
            lambda i: 3.0 if not i.verified else 0.0,
        ))
        self._rules.append((
            "empty payload",
            lambda i: 1.0 if not i.payload else 0.0,
        ))
        self._rules.append((
            "vague action (< 5 chars)",
            lambda i: 1.5 if len(i.action) < 5 else 0.0,
        ))

    def add_rule(self, name: str, fn) -> None:
        """Add a custom stress rule. fn(Intent) → float."""
        self._rules.append((name, fn))

    def compute(self, intent: Intent) -> StressReport:
        """
        Compute total stress displacement for the given intent.

        Returns a StressReport with displacement and contributing factors.
        """
        total_x = 0.0
        factors: List[str] = []

        for rule_name, rule_fn in self._rules:
            contribution = rule_fn(intent)
            if contribution > 0:
                total_x += contribution
                factors.append(f"{rule_name} (+{contribution:.1f})")
                logger.debug(
                    f"[MessageStress] {rule_name}: +{contribution:.1f} "
                    f"(action={intent.action!r})"
                )

        if not factors:
            logger.debug(
                f"[MessageStress] Zero stress — action={intent.action!r}"
            )

        return StressReport(
            intent=intent,
            displacement=total_x,
            factors=factors,
            max_stress=self._elastic_limit,
        )
