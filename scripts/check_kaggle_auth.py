"""Safe authentication and connectivity checker for Kaggle CLI.

This script tests Kaggle CLI availability and credential status without ever
printing, logging, or exposing secret API tokens.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def check_kaggle_cli() -> dict[str, str | bool]:
    """Check whether kaggle CLI is installed and responsive."""
    # Find kaggle executable
    repo_root = Path(__file__).resolve().parent.parent
    candidate_bins = [
        Path(sys.prefix) / "Scripts" / "kaggle.exe",
        repo_root / ".venv" / "Scripts" / "kaggle.exe",
        Path("kaggle"),
    ]
    kaggle_bin = Path("kaggle")
    for cand in candidate_bins:
        if cand.exists():
            kaggle_bin = cand
            break

    results = {
        "installed": False,
        "version": "unknown",
        "authenticated": False,
        "username": "unknown",
        "credential_type": "none",
        "error_message": "",
    }

    # 1. Version check
    try:
        proc = subprocess.run(
            [str(kaggle_bin), "--version"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            results["installed"] = True
            results["version"] = proc.stdout.strip()
        else:
            results["error_message"] = proc.stderr.strip()
            return results
    except FileNotFoundError:
        results["error_message"] = "kaggle executable not found in PATH or virtualenv."
        return results

    # 2. Check credential presence without printing contents
    kaggle_dir = Path.home() / ".kaggle"
    token_file = kaggle_dir / "access_token"
    json_file = kaggle_dir / "kaggle.json"

    if "KAGGLE_API_TOKEN" in os.environ:
        results["credential_type"] = "environment_variable (KAGGLE_API_TOKEN)"
    elif "KAGGLE_USERNAME" in os.environ and "KAGGLE_KEY" in os.environ:
        results["credential_type"] = "environment_variables (KAGGLE_USERNAME / KAGGLE_KEY)"
    elif token_file.exists():
        results["credential_type"] = f"token_file ({token_file})"
    elif json_file.exists():
        results["credential_type"] = f"json_file ({json_file})"

    # 3. Connectivity check: attempt benign API call (list own datasets)
    try:
        api_proc = subprocess.run(
            [str(kaggle_bin), "datasets", "list", "-m"],
            capture_output=True,
            text=True,
            check=False,
        )
        if api_proc.returncode == 0:
            results["authenticated"] = True
            # Extract username safely if present
            for line in api_proc.stdout.splitlines():
                if "/" in line:
                    parts = line.split()[0].split("/")
                    if len(parts) == 2:
                        results["username"] = parts[0]
                        break
        else:
            # Mask any accidental sensitive output in error messages
            err = api_proc.stdout + " " + api_proc.stderr
            clean_err = "\n".join(
                line for line in err.splitlines() if not any(k in line.lower() for k in ["key=", "token="])
            )
            results["error_message"] = clean_err.strip()
    except (subprocess.SubprocessError, OSError) as e:
        results["error_message"] = str(e)

    return results


if __name__ == "__main__":
    res = check_kaggle_cli()
    print("==================================================")
    print("CRC Analyst — Kaggle CLI & Authentication Status")
    print("==================================================")
    print(f"Kaggle CLI Installed : {res['installed']} ({res['version']})")
    print(f"Credential Found     : {res['credential_type']}")
    print(f"Authentication Valid : {res['authenticated']}")
    if res["authenticated"]:
        print(f"Active Kaggle User   : {res['username']}")
        print("Status               : READY FOR REMOTE EXECUTION")
    else:
        print("Status               : UNAUTHENTICATED / PENDING SETUP")
        print("\nSetup Instructions:")
        print("  Option 1: In your terminal, run:")
        print("            .venv\\Scripts\\kaggle.exe auth login")
        print("  Option 2: Generate an API token at https://www.kaggle.com/settings/api")
        print("            and place kaggle.json at: %USERPROFILE%\\.kaggle\\kaggle.json")
        print("  Option 3: Set environment variables: $env:KAGGLE_USERNAME and $env:KAGGLE_KEY")
    print("==================================================")
