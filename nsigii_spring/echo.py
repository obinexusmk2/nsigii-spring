"""
nsigii_spring.echo
==================
EchoVerifier — loopback round-trip verification.

Simulates the NSIGII "loopback addressing" concept from NSIGII_NotA:
an intent is sent out, echoed back, and the echo is compared to the
original. Divergence between sent and echoed payload raises stress.
"""

from __future__ import annotations
from typing import Callable, Optional, Dict, Any
import logging
import copy

from nsigii_core.types import Intent, TridentChannel, NSIGIIPillar
from nsigii_spring.verifier import SpringVerifier, VerificationResult

logger = logging.getLogger("nsigii.spring.echo")

EchoFn = Callable[[Intent], Intent]   # transforms the intent on the loopback


def _default_echo(intent: Intent) -> Intent:
    """Default echo: return an identical copy (perfect round-trip)."""
    return copy.deepcopy(intent)


class EchoVerifier:
    """
    Verifies an intent by sending it through a loopback and comparing
    the echo to the original. Divergence increases stress.

    Parameters
    ----------
    echo_fn   : Callable that simulates the loopback (default: perfect echo).
    verifier  : SpringVerifier to use for final assessment.
    """

    def __init__(
        self,
        echo_fn:  Optional[EchoFn]       = None,
        verifier: Optional[SpringVerifier] = None,
    ):
        self._echo_fn  = echo_fn  or _default_echo
        self._verifier = verifier or SpringVerifier()

    def verify(self, intent: Intent) -> VerificationResult:
        """
        Round-trip the intent through the echo function.
        Add divergence stress, then apply SpringVerifier.
        """
        echo = self._echo_fn(intent)

        # Measure divergence: compare payload keys & values
        divergence = self._measure_divergence(intent.payload, echo.payload)

        if divergence > 0:
            # Inject divergence as a custom stress rule
            self._verifier._stressor.add_rule(
                f"echo divergence ({divergence} fields)",
                lambda i, d=divergence: float(d) * 2.0,
            )
            logger.warning(
                f"[EchoVerifier] Divergence={divergence} for "
                f"action={intent.action!r}"
            )
        else:
            logger.debug(
                f"[EchoVerifier] Perfect echo — action={intent.action!r}"
            )

        return self._verifier.verify(intent)

    @staticmethod
    def _measure_divergence(
        original: Dict[str, Any], echo: Dict[str, Any]
    ) -> int:
        """Count the number of payload fields that differ between original and echo."""
        all_keys = set(original) | set(echo)
        diverged = sum(
            1 for k in all_keys
            if original.get(k) != echo.get(k)
        )
        return diverged
