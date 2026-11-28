"""Smoke tests for Streamlit application pages and demo profiles (Prompt 13)."""

import importlib.util
from pathlib import Path
import pytest

from crc_analyst.inference.service import PredictionService
from crc_analyst.inference.validator import InputValidator


def check_script_syntax(file_path: Path):
    """Verify that a python file compiles without syntax errors."""
    code = file_path.read_text(encoding="utf-8")
    compile(code, str(file_path), "exec")


def test_app_styling_module():
    from app.utils import styling
    assert hasattr(styling, "apply_custom_styling")
    assert hasattr(styling, "render_disclaimer_banner")


def test_app_pages_syntax():
    app_root = Path("app")
    check_script_syntax(app_root / "Home.py")

    pages = list((app_root / "pages").glob("*.py"))
    assert len(pages) == 5, f"Expected 5 pages, found {len(pages)}"
    for p in pages:
        check_script_syntax(p)


def test_demo_profiles_validation_and_predictions():
    validator = InputValidator()
    service = PredictionService()

    demos = {
        "data/demo_profiles/demo_crc_sample.csv": "CRC-associated",
        "data/demo_profiles/demo_inconclusive_sample.csv": "inconclusive",
        "data/demo_profiles/demo_control_sample.csv": "healthy-like",
    }

    for path_str, expected_label in demos.items():
        path = Path(path_str)
        assert path.exists(), f"Demo profile missing: {path}"
        val_res = validator.validate_csv(path)
        assert val_res.is_valid, f"Demo profile failed validation: {val_res.messages}"

        inf_res = service.predict(val_res.cleaned_df)
        assert inf_res.predicted_label == expected_label, (
            f"Expected {expected_label}, got {inf_res.predicted_label} (score: {inf_res.model_score:.4f})"
        )
