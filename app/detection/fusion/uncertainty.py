"""Uncertainty and inter-model disagreement estimation for EAMF."""

import math
import numpy as np


def compute_disagreement(scores: list[float]) -> float:
    """Compute normalized standard deviation across detector scores."""
    if len(scores) < 2:
        return 0.0
    return round(float(np.std(scores)), 4)


def compute_entropy_uncertainty(prob: float) -> float:
    """Binary Shannon entropy normalized to [0, 1] as epistemic uncertainty."""
    p = min(max(prob, 1e-6), 1.0 - 1e-6)
    entropy = -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))
    return round(entropy, 4)
