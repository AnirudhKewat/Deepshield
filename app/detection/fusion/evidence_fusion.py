"""Evidence-Aware Multimodal Fusion (EAMF) engine.

Evaluates detector reliability, calibrates scores, detects inter-model disagreement,
handles missing modalities, and can return INCONCLUSIVE instead of forcing a binary label.
"""

from dataclasses import dataclass
from typing import Any
from app.detection.fusion.score_calibration import calibrate_score
from app.detection.fusion.uncertainty import compute_disagreement, compute_entropy_uncertainty


@dataclass
class ModalityEvidence:
    model_name: str
    model_version: str
    raw_score: float
    reliability: float  # [0, 1] based on input quality / applicability
    calibrated_score: float = 0.5
    preprocessing_info: dict[str, Any] | None = None


def fuse_evidence(evidences: list[ModalityEvidence], missing_modalities: list[str] | None = None) -> dict[str, Any]:
    """Perform reliability-weighted Evidence-Aware Multimodal Fusion."""
    missing = missing_modalities or []
    if not evidences:
        return {
            "overall_label": "INCONCLUSIVE",
            "fused_score": None,
            "uncertainty": 1.0,
            "disagreement": 0.0,
            "summary": "No usable detector evidence was available.",
            "limitations": "All modalities failed or were unavailable.",
            "calibrated_runs": [],
        }

    total_weight = 0.0
    weighted_sum = 0.0
    calibrated_scores: list[float] = []
    calibrated_runs: list[dict[str, Any]] = []

    for ev in evidences:
        cal = calibrate_score(ev.raw_score)
        ev.calibrated_score = cal
        weight = max(0.05, float(ev.reliability))
        weighted_sum += cal * weight
        total_weight += weight
        calibrated_scores.append(cal)
        calibrated_runs.append(
            {
                "model_name": ev.model_name,
                "model_version": ev.model_version,
                "raw_score": ev.raw_score,
                "calibrated_score": cal,
                "reliability": ev.reliability,
                "preprocessing_info": ev.preprocessing_info or {},
            }
        )

    fused_score = round(weighted_sum / total_weight, 4)
    disagreement = compute_disagreement(calibrated_scores)
    entropy_unc = compute_entropy_uncertainty(fused_score)
    combined_uncertainty = round(min(1.0, 0.5 * entropy_unc + 0.5 * min(1.0, disagreement * 2.5)), 4)
    avg_reliability = sum(e.reliability for e in evidences) / len(evidences)

    # EAMF decision rule: return INCONCLUSIVE when reliability is low,
    # disagreement is high, or score sits in the ambiguous middle band.
    if avg_reliability < 0.45 or disagreement > 0.25 or (0.40 <= fused_score <= 0.60):
        overall_label = "INCONCLUSIVE"
        summary = (
            f"INCONCLUSIVE: Fused indicator is {fused_score:.2f} with disagreement {disagreement:.2f} "
            f"and uncertainty {combined_uncertainty:.2f}. Available evidence is insufficient for a "
            "definitive authenticity assessment."
        )
    elif fused_score > 0.60:
        overall_label = "ELEVATED_MANIPULATION_RISK"
        summary = (
            f"ELEVATED MANIPULATION RISK: Reliability-weighted fused score is {fused_score:.2f} "
            f"(uncertainty {combined_uncertainty:.2f})."
        )
    else:
        overall_label = "LOW_MANIPULATION_RISK"
        summary = (
            f"LOW MANIPULATION RISK: Reliability-weighted fused score is {fused_score:.2f} "
            f"(uncertainty {combined_uncertainty:.2f})."
        )

    limitations_parts = [
        "Model scores are forensic indicators, not legal proof of authenticity or manipulation.",
        "Cross-dataset generalization may degrade under heavy compression or unseen generators.",
    ]
    if missing:
        limitations_parts.append(f"Unavailable modalities not evaluated: {', '.join(missing)}.")

    return {
        "overall_label": overall_label,
        "fused_score": fused_score,
        "uncertainty": combined_uncertainty,
        "disagreement": disagreement,
        "summary": summary,
        "limitations": " ".join(limitations_parts),
        "calibrated_runs": calibrated_runs,
    }
