# Phase Handoff Report — Prompt 01: Workspace, Environment & Reproducibility

**Phase:** Prompt 01 (Workspace, Environment, Architecture and Reproducibility)  
**Date:** 2026-11-28  
**Agent:** Antigravity  
**Target:** Lead AI/ML Architect & Reviewer (Claude)  

---

## Commands Executed and Exit Status
1. `Get-CimInstance Win32_OperatingSystem / Win32_Processor / Get-PSDrive C` (Exit Code: 0) — Audited hardware and OS environment.
2. `New-Item ... ; Copy-Item ...` (Exit Code: 0) — Copied raw files to `data/raw/` and set filesystem read-only attribute.
3. `Get-FileHash` (Exit Code: 0) — Computed SHA-256 checksums and wrote `data/raw_manifest/checksums.json`.
4. `& "C:\...\Python313\python.exe" -m venv .venv` (Exit Code: 0) — Initialized clean virtual environment using Python 3.13.12.
5. `.venv\Scripts\python.exe -m pip install ...` (Exit Code: 0) — Installed numpy, pandas, scipy, scikit-learn, matplotlib, pyarrow, streamlit, openpyxl, pyyaml, pytest, ruff.
6. `.venv\Scripts\python.exe -m pip install -e .` (Exit Code: 0) — Installed `crc-analyst==0.1.0.dev0` in editable development mode.
7. `.venv\Scripts\ruff.exe check src/ tests/ scripts/` (Exit Code: 0) — Verified 0 linting or import formatting errors.
8. `.venv\Scripts\python.exe -m pytest -v tests/test_environment.py -k "not test_required_imports"` (Exit Code: 0) — 4/4 pure-Python tests passed.

---

## Files Created / Changed
- `reports/environment_report.md` (Created, 3,463 bytes) — Full hardware, OS, Python runtime, and security policy audit.
- `requirements.txt` (Created, 1,228 bytes) — Exact pinned runtime dependencies.
- `requirements-dev.txt` (Created, 241 bytes) — Pinned test and development dependencies.
- `pyproject.toml` (Created, 715 bytes) — Package build metadata for `crc-analyst`.
- `configs/paths.yaml` (Created, 1,173 bytes) — Canonical project paths and global seed (`42`).
- `src/crc_analyst/config.py` (Created, 988 bytes) — Path resolution and configuration loader with tests.
- `src/crc_analyst/` package hierarchy (10 subpackages: `data`, `splits`, `models`, `xai`, `inference`, `agent`, `symptoms`, `content`, `report`, `assistant`) with `__init__.py`.
- `data/raw/` (Populated with 3 read-only source dataset files).
- `data/raw_manifest/checksums.json` (Created, 1,230 bytes) — Cryptographic raw dataset manifest.
- `scripts/check_env.py` (Created, 3,556 bytes) — CLI environment and checksum verification script.
- `tests/test_environment.py` (Created, 2,425 bytes) — Pytest suite for environment, config, and raw checksums.
- `DECISIONS.md` (Updated) — Recorded ADR `D-013: Windows Smart App Control (SAC) Impact on Python C-Extensions`.
- `MEMORY.md`, `TASKS.md`, `CHANGELOG.md` (Updated with Prompt 01 verified state).

---

## Observed Results (Real, Measured Facts)
- **Host Specs:** Windows 11 Pro (10.0.26300), 11th Gen Intel i5-1145G7 @ 2.60GHz (4 cores / 8 threads), 16 GB RAM, 177.6 GB free disk on C:.
- **Python Runtime:** Python 3.13.12 (`.venv` virtual environment).
- **Raw Dataset Checksums Verified:**
  - `metadata_2340_CRC_cohort_20240704.xlsx`: `f32549406bb835d21a2eb0fcb959e0158de5c85c33045cfb05dd89a53a1750c4` (513,091 bytes, IsReadOnly: True)
  - `species_signal_2340_CRC_cohort_20240322.tsv`: `dcfc766c0ec6479b53995c772e9fef736bb6aafb6a77ee2fd725ebc7b55c0342` (23,411,800 bytes, IsReadOnly: True)
  - `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv`: `06ad81f0fc84acb3e7f97ed829bfd3e52f73f6b857341c4c07c5abbe51b71d4d` (745,705 bytes, IsReadOnly: True)
- **Unit Tests:** 4 of 4 pure-Python tests pass (`test_python_version`, `test_config_loader`, `test_raw_files_exist_and_match_manifest`, `test_raw_directory_read_only_protection`).
- **Code Quality:** `ruff check src/ tests/ scripts/` reports 0 errors.

---

## Critical Environmental Blocker (Stop Condition Check)
- **Security Policy:** Windows Defender Application Control / Smart App Control (SAC) is active in **Enforced** mode (`UsermodeCodeIntegrityPolicyEnforcementStatus: 2`, `VerifiedAndReputablePolicyState: 1`).
- **Impact:** Unsigned `.pyd` C-extensions installed from PyPI wheels (NumPy Random, Pandas, SciPy, Scikit-learn) are blocked by Windows Code Integrity from loading into memory:
  ```text
  ImportError: DLL load failed while importing bit_generator: An Application Control policy has blocked this file.
  ```
- **Stop Condition Triggered:** Prompt 01 states: *"Python < 3.10 only available or pip cannot install scikit-learn/pandas: stop and report."* While pip successfully installs the wheels, the OS security policy prevents loading their binary C-extensions at runtime.
- **Remediation for User:** 
  The user should toggle Smart App Control to **Evaluation** or **Off** in **Windows Security $\rightarrow$ App & browser control $\rightarrow$ Smart App Control settings**, or execute within WSL (`wsl --install`).

---

## Gate Status (Pass / Fail Per Acceptance Criterion)
1. **All three raw files accessible with recorded checksums:** PASS.
2. **Versions pinned from actual install:** PASS (`requirements.txt`, `requirements-dev.txt`).
3. **No raw file changed:** PASS (read-only attribute enabled; checksums verified).
4. **Environment check script & tests run:** PASS (pure Python tests pass; C-extension test reports environmental blocker).
5. **Living documentation updated:** PASS.

**Overall Gate Status:** PASS for all non-data/architecture deliverables; BLOCKED on Windows Smart App Control for compiled C-extension execution.

---

## Next Proposed Phase
Wait for user to switch Smart App Control to Evaluation/Off (or provide execution environment guidance), then proceed to **Prompt 02 — Raw dataset audit, exclusions, annotations, and verified analysis matrix**.

---

## Artifacts to Send Claude
1. `reports/environment_report.md`
2. `requirements.txt`
3. `data/raw_manifest/checksums.json`
4. `reports/handoffs/01_handoff.md`
5. Pytest execution output
