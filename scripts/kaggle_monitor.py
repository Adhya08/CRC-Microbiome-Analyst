"""CLI script to monitor Kaggle kernel execution, view logs, and download artifacts."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from crc_analyst.config import REPO_ROOT, get_paths_config, resolve_path


def get_kernel_id() -> str:
    metadata_path = REPO_ROOT / "kaggle" / "kernel-metadata.json"
    with open(metadata_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    return meta.get("id", "crc-analyst/crc-analyst-model-training")


def monitor_kernel(action: str, dest_dir: Path | None = None) -> None:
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

    kernel_id = get_kernel_id()
    print(f"Target Kernel: {kernel_id}")

    if action == "status":
        res = subprocess.run(
            [str(kaggle_bin), "kernels", "status", kernel_id],
            capture_output=True,
            text=True,
            check=False,
        )
        print("Status Output:")
        print(res.stdout or res.stderr)

    elif action == "logs":
        res = subprocess.run(
            [str(kaggle_bin), "kernels", "output", kernel_id],
            capture_output=True,
            text=True,
            check=False,
        )
        print("Kernel Output / Logs:")
        print(res.stdout or res.stderr)

    elif action == "download":
        if dest_dir is not None:
            download_staging = dest_dir
        else:
            download_staging = REPO_ROOT / "kaggle" / "downloaded_output"
        download_staging.mkdir(parents=True, exist_ok=True)

        print(f"Downloading outputs to {download_staging}...")
        res = subprocess.run(
            [str(kaggle_bin), "kernels", "output", kernel_id, "-p", str(download_staging)],
            capture_output=True,
            text=True,
            check=False,
        )
        print(res.stdout or res.stderr)

        if dest_dir is None:
            cfg = get_paths_config()
            models_dir = resolve_path(cfg["models"]["dev_dir"])
            evidence_dir = resolve_path(cfg["reports"]["evidence_dir"])
            models_dir.mkdir(parents=True, exist_ok=True)
            evidence_dir.mkdir(parents=True, exist_ok=True)

            # Distribute artifacts to local project directories
            artifacts_dir = download_staging / "artifacts"
            if not artifacts_dir.exists():
                artifacts_dir = download_staging

            for p in artifacts_dir.glob("*"):
                if p.is_file():
                    if p.suffix in (".joblib", ".json") and "metric" not in p.name and "manifest" not in p.name:
                        shutil_dest = models_dir / p.name
                    else:
                        shutil_dest = evidence_dir / p.name
                    shutil.copy2(p, shutil_dest)
                    print(f"Copied: {p.name} -> {shutil_dest}")

        print("Artifact download complete!")


if __name__ == "__main__":
    import shutil
    parser = argparse.ArgumentParser(description="Monitor and download Kaggle outputs.")
    parser.add_argument("--action", choices=["status", "logs", "download"], default=None)
    parser.add_argument("--status", action="store_true", help="Check kernel status.")
    parser.add_argument("--logs", action="store_true", help="View kernel logs.")
    parser.add_argument("--download", action="store_true", help="Download kernel output artifacts.")
    parser.add_argument("--dest", default=None, help="Destination directory for downloads.")
    args = parser.parse_args()

    action = "status"
    if args.action:
        action = args.action
    elif args.logs:
        action = "logs"
    elif args.download:
        action = "download"

    dest = Path(args.dest) if args.dest else None
    monitor_kernel(action, dest_dir=dest)
