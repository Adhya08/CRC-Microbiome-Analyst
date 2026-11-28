"""Schemas for Explainable AI (XAI) and Model Evidence Artifacts."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


@dataclass
class FeatureContribution:
    """Per-feature attribution for a single patient profile."""
    msp_id: str
    species_name: str
    genus_name: str
    family_name: str
    gtdb_classification: str
    raw_abundance: float
    transformed_value: float
    coefficient: float
    contribution: float  # contribution = coefficient * transformed_value
    direction: str       # "increases_risk" (CRC-associated) | "decreases_risk" (Healthy-associated)


@dataclass
class SampleExplanation:
    """Structured explanation for a single prediction."""
    sample_id_hash: str
    model_version: str
    model_hash: str
    method: str  # "exact_linear_decomposition"
    intercept: float
    logit: float
    calibrated_probability: float
    operating_threshold: float
    decision: str  # "CRC-associated" | "healthy-like" | "inconclusive"
    top_positive_contributions: list[FeatureContribution]  # features pushing towards CRC
    top_negative_contributions: list[FeatureContribution]  # features pushing towards healthy
    total_active_features: int
    reconstruction_error: float
    caveat: str = (
        "Statistical associations identified from metagenomic abundance signals. "
        "These microbial markers are observational correlations, not proven causal drivers. "
        "Not for clinical diagnosis."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# Type alias for downstream module integration
ExplanationResult = SampleExplanation


@dataclass
class ModelEvidenceIndex:
    """Cryptographic manifest index of all evidence artifacts for the application."""
    index_version: str
    generated_at_utc: str
    model_pipeline_sha256: str
    feature_schema_sha256: str
    artifacts: dict[str, dict[str, Any]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# Type alias for downstream module integration
ExplanationResult = SampleExplanation
