"""
nsigii-spring
=============
Spring Physics Verifier for NSIGII message integrity.

Inspired by nonlinear spring mechanics: a message under
"tension" (stress / uncertainty) should snap back to a
neutral (verified) state when force is removed. If the
spring breaks (exceeds elastic limit), the message is rejected.

Components
----------
- SpringModel       : Hooke's-law spring with nonlinear extension
- MessageStress     : Computes stress on an Intent payload
- SpringVerifier    : Applies the spring model to verify messages
- EchoVerifier      : Loopback echo — verifies a message by round-trip
"""

from nsigii_spring.model import SpringModel, SpringState
from nsigii_spring.stress import MessageStress, StressReport
from nsigii_spring.verifier import SpringVerifier, VerificationResult
from nsigii_spring.echo import EchoVerifier

__version__ = "0.1.0"
__all__ = [
    "SpringModel", "SpringState",
    "MessageStress", "StressReport",
    "SpringVerifier", "VerificationResult",
    "EchoVerifier",
]
