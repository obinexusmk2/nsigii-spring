# nsigii-spring

**NSIGII Spring Physics Verifier**: nonlinear spring model for intent integrity.

Part of the **OBINexus NSIGII Python SDK Suite**.

## Overview

The spring verifier applies Hooke's Law (F = kx) to model the elasticity of intent — how much deviation from expected behaviour is acceptable before a message is rejected. Four states model the progression from normal operation to system failure.

```
NEUTRAL → ELASTIC → YIELDING → BROKEN
```

## Key Components

- **`SpringModel`** — classifies displacement `x` into `SpringState`; computes `potential_energy = 0.5 × k × x²`
- **`SpringState`** — enum: `NEUTRAL` (x=0), `ELASTIC` (x≤limit), `YIELDING` (near limit), `BROKEN` (x>limit)
- **`SpringVerifier`** — wraps `SpringModel`; verifies `Intent` against elastic limit; returns `VerifyResult`
- **`VerifyResult`** — dataclass: `passed: bool`, `spring_state`, `energy`, `displacement`

## Usage

```python
from nsigii_spring.verifier import SpringVerifier
from nsigii_core.types import Intent, NSIGIIPillar, TridentChannel

verifier = SpringVerifier(k=1.0, elastic_limit=5.0)
intent = Intent("drift.green", NSIGIIPillar.NEVER_A_PROBLEM, TridentChannel.VERIFIER, {"dr": -1.2})
result = verifier.verify(intent)
print(result.passed)        # True
print(result.spring_state)  # SpringState.ELASTIC
```

## License

OBINexus Sovereign License 1.0 — © Nnamdi Michael Okpala / OBINexus
