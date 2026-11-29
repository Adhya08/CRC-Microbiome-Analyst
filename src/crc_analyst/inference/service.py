"""Prediction service for executing calibrated model inference on validated microbiome profiles."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Optional, Union
import joblib
import pandas as pd

from crc_analyst.inference.schema import ErrorCode, InferenceResult, ScoreType

DEFAULT_MODEL_PATH = Path("models/final/final_model_pipeline.joblib")
DEFAULT_SCHEMA_PATH = Path("models/final/feature_schema.json")
DEFAULT_MANIFEST_PATH = Path("models/final/artifact_manifest.json")

_HASH_CACHE: dict[str, tuple[float, str]] = {}
_PIPELINE_CACHE: dict[str, Any] = {}


def compute_sha256(filepath: Path) -> str:
    """Compute hex SHA-256 digest of a file with mtime caching for high performance."""
    path_key = str(filepath.resolve())
    mtime = filepath.stat().st_mtime
    if path_key in _HASH_CACHE and _HASH_CACHE[path_key][0] == mtime:
        return _HASH_CACHE[path_key][1]

    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    digest = h.hexdigest()
    _HASH_CACHE[path_key] = (mtime, digest)
    return digest


def load_cached_pipeline(model_path: Union[str, Path]) -> Any:
    """Load and cache model pipeline in memory to prevent redundant unpickling."""
    path_key = str(Path(model_path).resolve())
    if path_key not in _PIPELINE_CACHE:
        _PIPELINE_CACHE[path_key] = joblib.load(model_path)
    return _PIPELINE_CACHE[path_key]


class PredictionService:
    """Manages model loading, hash verification, and prediction execution."""

    def __init__(
        self,
        model_path: Union[str, Path] = DEFAULT_MODEL_PATH,
        schema_path: Union[str, Path] = DEFAULT_SCHEMA_PATH,
        manifest_path: Optional[Union[str, Path]] = DEFAULT_MANIFEST_PATH,
        verify_hashes: bool = True,
    ):
        self.model_path = Path(model_path)
        self.schema_path = Path(schema_path)
        self.manifest_path = Path(manifest_path) if manifest_path else None
        self.verify_hashes = verify_hashes

        self._load_metadata()
        self._load_pipeline()


    def _load_metadata(self) -> None:
        if not self.schema_path.exists():
            raise FileNotFoundError(f"Schema not found: {self.schema_path}")
        
        self.schema_hash = compute_sha256(self.schema_path)
        with open(self.schema_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.ordered_features: list[str] = data.get("ordered_features", [])
        self.decision_threshold: float = float(data.get("operating_threshold", 0.475))
        abstention = data.get("abstention_band", [0.425, 0.525])
        self.abstention_lower: float = float(abstention[0])
        self.abstention_upper: float = float(abstention[1])
        self.schema_version: str = data.get("schema_version", "1.0.0")

    def _load_pipeline(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model pipeline not found: {self.model_path}")
        
        self.model_hash = compute_sha256(self.model_path)
        
        # Verify against manifest if requested
        if self.verify_hashes and self.manifest_path and self.manifest_path.exists():
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            artifacts = manifest.get("artifacts", {})
            model_entry = artifacts.get(self.model_path.name)
            if model_entry and "sha256" in model_entry:
                expected_hash = model_entry["sha256"]
                if self.model_hash != expected_hash:
                    raise ValueError(
                        f"Model SHA-256 mismatch! Expected {expected_hash}, got {self.model_hash}"
                    )

        self.pipeline = load_cached_pipeline(self.model_path)

    def predict(self, features_df: pd.DataFrame) -> InferenceResult:
        """Run calibrated inference on a single validated sample row."""
        # Ensure column order matches schema exactly
        cols_lower = [c.lower() for c in features_df.columns]
        expected_cols = [f.lower() for f in self.ordered_features]
        
        if cols_lower != expected_cols:
            # Reorder
            aligned_df = features_df[[f.lower() for f in self.ordered_features]].copy()
        else:
            aligned_df = features_df

        # Predict probability for class 1 (CRC)
        probas = self.pipeline.predict_proba(aligned_df)
        p_crc = float(probas[0, 1])

        # Evaluate abstention band and decision threshold
        is_abstained = self.abstention_lower <= p_crc <= self.abstention_upper

        if is_abstained:
            predicted_label = "inconclusive"
            status = "INCONCLUSIVE"
        elif p_crc >= self.decision_threshold:
            predicted_label = "CRC-associated"
            status = "SUCCESS"
        else:
            predicted_label = "healthy-like"
            status = "SUCCESS"

        timestamp_utc = datetime.now(timezone.utc).isoformat()

        return InferenceResult(
            status=status,
            predicted_label=predicted_label,
            model_score=p_crc,
            score_type=ScoreType.CALIBRATED_PROBABILITY,
            decision_threshold=self.decision_threshold,
            is_abstained=is_abstained,
            model_version=self.schema_version,
            model_sha256=self.model_hash,
            feature_schema_hash=self.schema_hash,
            execution_timestamp=timestamp_utc,
        )
