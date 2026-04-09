"""
nsigii_spring.verifier
======================
SpringVerifier — applies the spring model to verify NSIGII intents.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional
import logging
import time

from nsigii_core.types import Intent
from nsigii_spring.model import SpringModel, SpringState
from nsigii_spring.stress import MessageStress, StressReport

logger = logging.getLogger("nsigii.spring.verifier")


@dataclass
class VerificationResult:
    """Outcome of a SpringVerifier check."""
    intent        : Intent
    stress_report : StressReport
    spring_state  : SpringState
    passed        : bool
    timestamp     : float = field(default_factory=time.time)

    def __repr__(self) -> str:
        return (
            f"<VerificationResult action={self.intent.action!r} "
            f"state={self.spring_state.name} "
            f"passed={self.passed} "
            f"x={self.stress_report.displacement:.3f}>"
        )


class SpringVerifier:
    """
    Verifies NSIGII intents using a spring physics model.

    An intent passes verification if its computed stress displacement
    does not exceed the spring's elastic limit (i.e. the spring
    remains intact).

    Parameters
    ----------
    spring  : SpringModel to use. Defaults to k=1.0, limit=10.0.
    stressor: MessageStress instance. Defaults to built-in rules.
    """

    def __init__(
        self,
        spring:   Optional[SpringModel]  = None,
        stressor: Optional[MessageStress] = None,
    ):
        self._spring   = spring   or SpringModel()
        self._stressor = stressor or MessageStress(
            elastic_limit=self._spring.elastic_limit
        )
        self._history: List[VerificationResult] = []
        logger.info(f"[SpringVerifier] Initialised with {self._spring!r}")

    def verify(self, intent: Intent) -> VerificationResult:
        """
        Compute stress and apply the spring model.

        Returns VerificationResult with passed=True if spring is intact.
        """
        report = self._stressor.compute(intent)
        state  = self._spring.classify(report.displacement)
        passed = self._spring.is_intact(report.displacement)

        result = VerificationResult(
            intent=intent,
            stress_report=report,
            spring_state=state,
            passed=passed,
        )
        self._history.append(result)

        log = logger.info if passed else logger.warning
        log(
            f"[SpringVerifier] {'PASS' if passed else 'FAIL'} — "
            f"action={intent.action!r} x={report.displacement:.3f} "
            f"state={state.name}"
        )
        return result

    @property
    def history(self) -> List[VerificationResult]:
        return list(self._history)

    @property
    def pass_rate(self) -> float:
        if not self._history:
            return 0.0
        return sum(1 for r in self._history if r.passed) / len(self._history)
