"""Input parser and schema validator for user-submitted microbiome profiles."""

import io
import json
import re
from pathlib import Path
from typing import Union, Optional
import numpy as np
import pandas as pd

from crc_analyst.inference.schema import ErrorCode, ValidationResult

MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB
DEFAULT_SCHEMA_PATH = Path("models/final/feature_schema.json")
INJECTION_PATTERN = re.compile(r"^[=+\-@].*")


class InputValidator:
    """Validates user-submitted microbiome profile CSV against the production schema."""

    def __init__(self, schema_path: Union[str, Path] = DEFAULT_SCHEMA_PATH):
        self.schema_path = Path(schema_path)
        self._load_schema()

    def _load_schema(self) -> None:
        if not self.schema_path.exists():
            raise FileNotFoundError(f"Required feature schema not found at {self.schema_path}")
        with open(self.schema_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.ordered_features: list[str] = data.get("ordered_features", [])
        self.expected_feature_count: int = len(self.ordered_features)
        self.feature_set: set[str] = set(f.lower() for f in self.ordered_features)

    def validate_csv(self, file_source: Union[str, Path, bytes, io.BytesIO, io.StringIO]) -> ValidationResult:
        """Parse and validate CSV content."""
        raw_bytes: bytes

        if isinstance(file_source, (str, Path)) and Path(file_source).exists():
            path = Path(file_source)
            if path.stat().st_size > MAX_FILE_BYTES:
                return ValidationResult(
                    is_valid=False,
                    error_codes=[ErrorCode.E_FILE_SIZE],
                    messages=[f"File size exceeds 5MB limit: {path.stat().st_size} bytes."],
                )
            raw_bytes = path.read_bytes()
        elif isinstance(file_source, bytes):
            raw_bytes = file_source
        elif isinstance(file_source, io.BytesIO):
            raw_bytes = file_source.getvalue()
        elif isinstance(file_source, io.StringIO):
            raw_bytes = file_source.getvalue().encode("utf-8")
        elif isinstance(file_source, str):
            raw_bytes = file_source.encode("utf-8")
        else:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_FILE_TYPE],
                messages=["Unrecognized input source type."],
            )

        if len(raw_bytes) > MAX_FILE_BYTES:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_FILE_SIZE],
                messages=[f"File size exceeds 5MB limit: {len(raw_bytes)} bytes."],
            )

        if len(raw_bytes.strip()) == 0:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_EMPTY_FILE],
                messages=["Uploaded file is empty."],
            )

        # UTF-8 decoding
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_FILE_TYPE],
                messages=["File must be valid UTF-8 encoded text."],
            )

        # Check for spreadsheet formula injection in header or text cells
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_EMPTY_FILE],
                messages=["Uploaded file contains no data rows."],
            )

        for line_num, line in enumerate(lines[:10], start=1):
            tokens = [t.strip().strip('"').strip("'") for t in line.split(",")]
            for tok in tokens:
                if tok and INJECTION_PATTERN.match(tok):
                    # Exclude valid negative numbers
                    try:
                        float(tok)
                    except ValueError:
                        return ValidationResult(
                            is_valid=False,
                            error_codes=[ErrorCode.E_FORMULA_INJECTION],
                            messages=[f"Formula injection character detected at line {line_num}: '{tok}'."],
                        )

        # Check duplicate column headers in raw header line
        header_tokens = [h.strip().strip('"').strip("'").lower() for h in lines[0].split(",")]
        if len(header_tokens) != len(set(header_tokens)):
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_DUPLICATE_COLUMNS],
                messages=["Duplicate column headers detected."],
            )

        # Parse CSV
        try:
            df = pd.read_csv(io.StringIO(text))
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_FILE_TYPE],
                messages=[f"CSV parsing error: {str(e)}"],
            )

        if df.empty:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_EMPTY_FILE],
                messages=["CSV parsed into an empty table."],
            )

        # Check duplicate columns
        cols_lower = [c.lower() for c in df.columns]
        if len(cols_lower) != len(set(cols_lower)):
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_DUPLICATE_COLUMNS],
                messages=["Duplicate column headers detected."],
            )

        # Rename columns to lower case
        df.columns = cols_lower

        # Check for optional sample_id
        sample_id: Optional[str] = None
        if "sample_id" in df.columns:
            sample_id = str(df["sample_id"].iloc[0])
            df = df.drop(columns=["sample_id"])
        elif "id" in df.columns:
            sample_id = str(df["id"].iloc[0])
            df = df.drop(columns=["id"])

        # Check missing features
        present_features = set(df.columns)
        missing = self.feature_set - present_features
        if missing:
            sample_missing = sorted(list(missing))[:5]
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_MISSING_FEATURES],
                messages=[f"Missing {len(missing)} required features. Examples: {sample_missing}"],
            )

        # Extract only required features in exact ordered sequence
        try:
            feature_df = df[[f.lower() for f in self.ordered_features]].copy()
        except KeyError as e:
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_MISSING_FEATURES],
                messages=[f"Could not reorder columns: {str(e)}"],
            )

        # Ensure single row evaluation (take row 0)
        warnings: list[str] = []
        if len(feature_df) > 1:
            warnings.append(f"File contains {len(feature_df)} rows; only the first row will be assessed.")
            feature_df = feature_df.iloc[[0]].copy()

        # Check numeric and finite
        row_vals = feature_df.iloc[0]
        if not pd.to_numeric(row_vals, errors="coerce").notnull().all():
            non_numeric = row_vals[pd.to_numeric(row_vals, errors="coerce").isnull()].index.tolist()[:5]
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_NON_NUMERIC_VALUE],
                messages=[f"Non-numeric values found in features: {non_numeric}"],
            )

        numeric_df = feature_df.astype(float)
        vals_arr = numeric_df.values[0]

        if not np.isfinite(vals_arr).all():
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_NON_FINITE_VALUE],
                messages=["Non-finite values (NaN, Inf) detected in abundance profile."],
            )

        # Check negative abundance
        if (vals_arr < 0.0).any():
            neg_feats = numeric_df.columns[vals_arr < 0.0].tolist()[:5]
            return ValidationResult(
                is_valid=False,
                error_codes=[ErrorCode.E_NEGATIVE_ABUNDANCE],
                messages=[f"Negative abundance values detected in features: {neg_feats}"],
            )

        # Plausibility heuristic: check row sum
        row_sum = float(vals_arr.sum())
        if row_sum < 70.0 or row_sum > 110.0:
            warnings.append(
                f"Relative abundance sum is {row_sum:.2f}%. Standard profile sum is expected in [70.0, 110.0]%."
            )

        return ValidationResult(
            is_valid=True,
            error_codes=[],
            messages=["Profile successfully validated."],
            warnings=warnings,
            sample_id=sample_id,
            feature_count=len(self.ordered_features),
            cleaned_df=numeric_df,
        )
