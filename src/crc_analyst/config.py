"""Configuration and path resolution module for CRC Analyst."""

from pathlib import Path
from typing import Any

import yaml

# Global project random seed
GLOBAL_SEED: int = 42

# Root repository directory (assumed two levels above this file: src/crc_analyst/config.py -> root)
REPO_ROOT: Path = Path(__file__).resolve().parent.parent.parent


def get_paths_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load canonical project paths from paths.yaml."""
    if config_path is None:
        config_path = REPO_ROOT / "configs" / "paths.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    return config


def resolve_path(rel_or_abs_path: str) -> Path:
    """Resolve a relative path against REPO_ROOT."""
    p = Path(rel_or_abs_path)
    if p.is_absolute():
        return p
    return REPO_ROOT / p
