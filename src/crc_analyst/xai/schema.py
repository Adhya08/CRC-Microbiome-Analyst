"""Data schemas for Explainable AI (XAI) feature contributions."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class FeatureContribution:
    """Individual microbial feature contribution in transformed model space."""
    msp_id: str
    taxon_name: str                     # Resolved GTDB species or fallback
    raw_abundance: float
    transformed_value: float
    model_coefficient: float
    contribution_score: float           # coefficient * transformed_value
    direction: str                      # "CRC-associated" or "Healthy-associated"


@dataclass(frozen=True)
class ExplanationResult:
    """Structured per-sample explanation with mathematical fidelity verification."""
    sample_id: Optional[str]
    model_sha256: str
    model_intercept: float
    calculated_logit: float
    top_positive_contributions: List[FeatureContribution] = field(default_factory=list)
    top_negative_contributions: List[FeatureContribution] = field(default_factory=list)
    reconstruction_residual: float = 0.0  # |logit - (intercept + sum(contrib))|
    fidelity_verified: bool = False       # True if residual <= 1e-6
    method_name: str = "Transformed Linear Decomposition"
    caveat_text: str = (
        "Statistical model associations derived from regularized logistic regression. "
        "Does not imply biological causation or clinical biomarker status."
    )
