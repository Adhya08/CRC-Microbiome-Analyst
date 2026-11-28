"""CLI script to push datasets and kernels to Kaggle cloud.

This script enforces authentication pre-checks and explicit user consent before
any network transmission.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

# Ensure src in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from crc_analyst.config import REPO_ROOT


def push_to_kaggle(push_type: str, confirm: bool = False) -> None:
    candidate_bins = [
        Path(sys.prefix) / "Scripts" / "kaggle.exe",
        REPO_ROOT / ".venv" / "Scripts" / "kaggle.exe",
        Path("kaggle"),
    ]
    kaggle_bin = Path("kaggle")
    for cand in candidate_bins:
        if cand.exists():
            kaggle_bin = cand
            break

    staging_dir = REPO_ROOT / "kaggle" / "dataset" / "staging"
    kernel_dir = REPO_ROOT / "kaggle"

    # Pre-flight auth check
    auth_check = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "check_kaggle_auth.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    if "Authentication Valid : True" not in auth_check.stdout:
        print("ERROR: Kaggle authentication is not configured.")
        print("Please configure credentials before pushing:")
        print("  .venv\\Scripts\\kaggle.exe auth login")
        sys.exit(1)

    if not confirm:
        print("SAFETY WARNING: Network transmission requested.")
        print(f"Target: Kaggle ({push_type})")
        print("To proceed with upload, you must pass the --confirm flag.")
        sys.exit(1)

    if push_type in ("dataset", "all"):
        if not (staging_dir / "sample_metadata.csv").exists():
            print("ERROR: Staging dataset not found. Run python scripts/kaggle_prepare_dataset.py first.")
            sys.exit(1)
        print("Pushing private dataset to Kaggle...")
        staging_abs = str(staging_dir.resolve())
        # Try updating existing version first
        res = subprocess.run(
            [str(kaggle_bin), "datasets", "version", "-p", staging_abs, "-m", "Update training dataset"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0 and any(k in res.stderr.lower() for k in ["not found", "403", "forbidden"]):
            # Create fresh dataset
            res = subprocess.run(
                [str(kaggle_bin), "datasets", "create", "-p", staging_abs],
                capture_output=True,
                text=True,
                check=False,
            )
        print(res.stdout)
        if res.stderr:
            print(res.stderr)

    if push_type in ("kernel", "all"):
        print("Pushing training kernel to Kaggle...")
        kernel_abs = str(kernel_dir.resolve())
        res = subprocess.run(
            [str(kaggle_bin), "kernels", "push", "-p", kernel_abs],
            capture_output=True,
            text=True,
            check=False,
        )
        print(res.stdout)
        if res.stderr:
            print(res.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Push dataset or kernel to Kaggle.")
    parser.add_argument("--type", choices=["dataset", "kernel", "all"], default="all")
    parser.add_argument("--confirm", action="store_true", help="Explicit user confirmation for cloud transmission.")
    args = parser.parse_args()
    push_to_kaggle(args.type, confirm=args.confirm)
