"""Data schemas and typed results for inference and validation."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class ErrorCode(str, Enum):
    """Standardized error codes for input validation and inference failures."""
    E_FILE_TYPE = "E_FILE_TYPE"
    E_FILE_SIZE = "E_FILE_SIZE"
    E_EMPTY_FILE = "E_EMPTY_FILE"
    E_INVALID_ROW_COUNT = "E_INVALID_ROW_COUNT"
    E_HEADER_MISSING = "E_HEADER_MISSING"
    E_DUPLICATE_COLUMNS = "E_DUPLICATE_COLUMNS"
    E_MISSING_FEATURES = "E_MISSING_FEATURES"
    E_UNEXPECTED_FEATURES = "E_UNEXPECTED_FEATURES"
    E_FEATURE_COUNT_MISMATCH = "E_FEATURE_COUNT_MISMATCH"
    E_NON_NUMERIC_VALUE = "E_NON_NUMERIC_VALUE"
    E_NON_FINITE_VALUE = "E_NON_FINITE_VALUE"
    E_NEGATIVE_ABUNDANCE = "E_NEGATIVE_ABUNDANCE"
    E_SCALE_ANOMALY = "E_SCALE_ANOMALY"
    E_FORMULA_INJECTION = "E_FORMULA_INJECTION"
    E_DEMOGRAPHIC_INVALID = "E_DEMOGRAPHIC_INVALID"
    E_MODEL_UNAVAILABLE = "E_MODEL_UNAVAILABLE"
    E_HASH_MISMATCH = "E_HASH_MISMATCH"


@dataclass
class ValidationResult:
    """Structured result of input CSV profile validation."""
    is_valid: bool
    error_codes: list[ErrorCode] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sample_id: Optional[str] = None
    feature_count: int = 0
    schema_version: str = "1.0.0"
    cleaned_df: Optional[Any] = None  # pd.DataFrame when valid


class ScoreType(str, Enum):
    """Classification score representation."""
    UNCALIBRATED_SCORE = "UNCALIBRATED_SCORE"
    CALIBRATED_PROBABILITY = "CALIBRATED_PROBABILITY"


@dataclass(frozen=True)
class InferenceResult:
    """Structured output of microbiome model prediction."""
    status: str                         # "SUCCESS", "INCONCLUSIVE", "FAILED"
    predicted_label: str                # "CRC-associated", "healthy-like", "inconclusive"
    model_score: float
    score_type: ScoreType
    decision_threshold: float
    is_abstained: bool
    model_version: str
    model_sha256: str
    feature_schema_hash: str
    execution_timestamp: str
