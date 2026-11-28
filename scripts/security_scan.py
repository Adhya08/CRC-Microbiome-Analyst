"""Static security and secrets scanning script for repository audit (Prompt 14)."""

import os
from pathlib import Path
import re
import subprocess
import sys

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN (?:RSA )?PRIVATE KEY-----"), "Private Key Block"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS Access Key ID"),
    (re.compile(r"AIza[0-9A-Za-z-_]{35}"), "Google API Key"),
    (re.compile(r"sk-[0-9a-zA-Z]{32,}"), "OpenAI Secret Key"),
    (re.compile(r"ghp_[0-9a-zA-Z]{36}"), "GitHub Personal Access Token"),
]

EXCLUDE_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "site-packages"}


def check_git_tracked_sensitive_files() -> list[str]:
    """Verify that no .env files or raw patient data are tracked by git."""
    issues = []
    try:
        res = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True)
        tracked = res.stdout.splitlines()
        for f in tracked:
            if f == ".env" or f.endswith("/.env"):
                issues.append(f"CRITICAL: .env file is tracked in git: {f}")
            if f.startswith("data/raw/"):
                issues.append(f"CRITICAL: Raw data file is tracked in git: {f}")
    except Exception as e:
        issues.append(f"Warning: git command failed: {e}")
    return issues


def scan_file_for_secrets(filepath: Path) -> list[str]:
    """Scan file content for known secret patterns."""
    issues = []
    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(content):
                issues.append(f"Secret pattern detected [{label}] in {filepath}")
    except Exception as e:
        issues.append(f"Could not read {filepath}: {e}")
    return issues


def main() -> int:
    print("=" * 65)
    print("REPOSITORY SECURITY & SECRETS AUDIT SCAN")
    print("=" * 65)

    all_issues = []

    # 1. Check Git tracking
    git_issues = check_git_tracked_sensitive_files()
    if git_issues:
        all_issues.extend(git_issues)
        for iss in git_issues:
            print(f"[FAIL] {iss}")
    else:
        print("[PASS] No .env files or raw data files are tracked by Git.")

    # 2. Scan repository files
    scanned_count = 0
    repo_root = Path(".")
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for fname in files:
            fpath = Path(root) / fname
            if fpath.suffix in {".py", ".yaml", ".yml", ".json", ".md", ".toml", ".sh", ".txt"}:
                scanned_count += 1
                file_issues = scan_file_for_secrets(fpath)
                if file_issues:
                    all_issues.extend(file_issues)
                    for iss in file_issues:
                        print(f"[FAIL] {iss}")

    print(f"[INFO] Scanned {scanned_count} source and configuration files.")

    print("=" * 65)
    if not all_issues:
        print("RESULT: SECURITY SCAN PASSED (0 SECRETS DETECTED, CLEAN REPO).")
        return 0
    else:
        print(f"RESULT: SECURITY SCAN FAILED WITH {len(all_issues)} ISSUE(S).")
        return 1


if __name__ == "__main__":
    sys.exit(main())
