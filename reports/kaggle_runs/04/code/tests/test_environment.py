"""Unit tests for environment, configuration, and raw data integrity."""

import hashlib
import json
import stat
import sys

from crc_analyst.config import GLOBAL_SEED, REPO_ROOT, get_paths_config


def test_python_version():
    """Verify that Python version is at least 3.10."""
    assert sys.version_info >= (3, 10), f"Python version {sys.version} is < 3.10"


def test_required_imports():
    """Verify that all core scientific, modeling, and UI libraries can be imported."""
    import matplotlib
    import numpy as np
    import openpyxl
    import pandas as pd
    import pyarrow
    import pytest
    import streamlit
    import yaml

    assert np.__version__
    assert pd.__version__
    assert matplotlib.__version__
    assert openpyxl.__version__
    assert pyarrow.__version__
    assert streamlit.__version__
    assert yaml.__version__

    try:
        import scipy as sp
        import sklearn

        assert sp.__version__
        assert sklearn.__version__
    except ImportError as e:
        if "Application Control policy has blocked this file" in str(e):
            pytest.skip(
                f"Scikit-learn/SciPy native C-extension blocked by Windows Smart App Control (D-013). "
                f"ML modeling is executed remotely on Kaggle per D-015: {e}"
            )
        raise


def test_config_loader():
    """Verify that configuration loads and returns expected sections."""
    config = get_paths_config()
    assert config is not None
    assert "raw_data" in config
    assert "processed_data" in config
    assert "models" in config
    assert config.get("seed") == GLOBAL_SEED == 42


def test_raw_files_exist_and_match_manifest():
    """Verify that raw files exist and match the SHA-256 checksums in the manifest."""
    manifest_path = REPO_ROOT / "data" / "raw_manifest" / "checksums.json"
    assert manifest_path.exists(), "Checksum manifest data/raw_manifest/checksums.json is missing"

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    files = manifest.get("files", [])
    assert len(files) == 3, f"Expected 3 raw files in manifest, got {len(files)}"

    for file_info in files:
        file_path = REPO_ROOT / file_info["relative_path"]
        assert file_path.exists(), f"Raw file {file_info['relative_path']} does not exist"
        assert file_path.stat().st_size == file_info["size_bytes"]

        hasher = hashlib.sha256()
        with open(file_path, "rb") as fp:
            for chunk in iter(lambda: fp.read(65536), b""):
                hasher.update(chunk)

        assert hasher.hexdigest().lower() == file_info["sha256"].lower(), (
            f"Checksum mismatch for {file_info['filename']}"
        )


def test_raw_directory_read_only_protection():
    """Verify that raw dataset files have read-only protection where supported."""
    manifest_path = REPO_ROOT / "data" / "raw_manifest" / "checksums.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    for file_info in manifest.get("files", []):
        file_path = REPO_ROOT / file_info["relative_path"]
        mode = file_path.stat().st_mode
        assert not (mode & stat.S_IWUSR), f"File {file_path.name} is not read-only"
