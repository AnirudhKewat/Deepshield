"""Tests for Evidence-Aware Multimodal Fusion (EAMF)."""

from app.detection.fusion.evidence_fusion import ModalityEvidence, fuse_evidence


def test_eamf_returns_inconclusive_on_high_disagreement():
    evidences = [
        ModalityEvidence("ModelA", "1.0", 0.92, 0.9),
        ModalityEvidence("ModelB", "1.0", 0.08, 0.9),
    ]
    result = fuse_evidence(evidences)
    assert result["overall_label"] == "INCONCLUSIVE"
    assert result["disagreement"] > 0.25


def test_eamf_returns_inconclusive_on_low_reliability():
    evidences = [
        ModalityEvidence("ModelA", "1.0", 0.95, 0.2),
    ]
    result = fuse_evidence(evidences, missing_modalities=["audio_stream"])
    assert result["overall_label"] == "INCONCLUSIVE"
    assert "audio_stream" in result["limitations"]
