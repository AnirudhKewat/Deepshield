"""Temperature / logistic score calibration for heterogeneous detectors."""

import math


def calibrate_score(raw_score: float, temperature: float = 1.15, bias: float = 0.0) -> float:
    """Apply temperature-scaled logistic calibration to map raw scores to [0, 1]."""
    clipped = min(max(raw_score, 1e-4), 1.0 - 1e-4)
    logit = math.log(clipped / (1.0 - clipped))
    scaled = (logit + bias) / max(temperature, 0.1)
    prob = 1.0 / (1.0 + math.exp(-scaled))
    return round(prob, 4)
