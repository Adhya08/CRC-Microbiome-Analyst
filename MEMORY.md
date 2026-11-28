# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 01 (Workspace, Environment, Architecture and Reproducibility)  
**Status:** ENVIRONMENT SETUP COMPLETED / LOCAL C-EXTENSION BLOCKED BY SMART APP CONTROL  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Environment scaffolding, raw data custody, cryptographic checksums, package manifests, and architecture skeleton are fully established.
- **Python Runtime:** Python 3.13.12 active in `.venv` (`C:\Users\adhya\Documents\CRC-Microbiome-Analyst\.venv\Scripts\python.exe`).
- **Core Library Package:** `crc-analyst` installed in editable mode (`pip install -e .` -> version `0.1.0.dev0`).
- **Raw Data Files Verified (Read-Only in `data/raw/`):**
  - `metadata_2340_CRC_cohort_20240704.xlsx` (513,091 bytes, SHA-256: `f32549406bb835d21a2eb0fcb959e0158de5c85c33045cfb05dd89a53a1750c4`, IsReadOnly: True)
  - `species_signal_2340_CRC_cohort_20240322.tsv` (23,411,800 bytes, SHA-256: `dcfc766c0ec6479b53995c772e9fef736bb6aafb6a77ee2fd725ebc7b55c0342`, IsReadOnly: True)
  - `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` (745,705 bytes, SHA-256: `06ad81f0fc84acb3e7f97ed829bfd3e52f73f6b857341c4c07c5abbe51b71d4d`, IsReadOnly: True)
  - Manifest committed at `data/raw_manifest/checksums.json`.
- **Automated Tests:**
  - `tests/test_environment.py` passes 4/4 pure-Python tests: Python version, config loader, raw file manifest verification, read-only filesystem check.
  - `ruff check src/ tests/ scripts/`: 100% clean (0 errors).

---

## 2. Completed Work with Evidence

| Task / Item | Evidence / Artifact | Verification Date |
| :--- | :--- | :--- |
| Environment Hardware Audit | `reports/environment_report.md` | 2026-11-28 |
| Raw Data Custody & Checksums | `data/raw_manifest/checksums.json` | 2026-11-28 |
| Directory Skeleton & Package | `src/crc_analyst/` (10 subpackages) + `pyproject.toml` | 2026-11-28 |
| Configuration Loader & Paths | `configs/paths.yaml` + `src/crc_analyst/config.py` (SEED=42) | 2026-11-28 |
| Pinned Requirements | `requirements.txt` + `requirements-dev.txt` | 2026-11-28 |
| Environment Tests & Linter | `tests/test_environment.py`, `scripts/check_env.py`, `ruff` | 2026-11-28 |

---

## 3. Critical Environmental Blocker & User Action Needed

- **Blocker ID:** `D-013` (Windows 11 Smart App Control).
- **Symptom:** Unsigned binary `.pyd` C-extensions installed via standard PyPI wheels (NumPy Random, Pandas, SciPy, Scikit-learn) fail to load at runtime with:
  ```text
  ImportError: DLL load failed while importing ...: An Application Control policy has blocked this file.
  ```
- **Investigation:** Verified via `Win32_DeviceGuard` that `UsermodeCodeIntegrityPolicyEnforcementStatus: 2` (Enforced) and `VerifiedAndReputablePolicyState: 1` (Smart App Control: ON).
- **User Resolution Required:**
  To allow local model training and data analysis (Prompt 02 onwards), the user must:
  1. Open **Windows Security** $\rightarrow$ **App & browser control** $\rightarrow$ **Smart App Control settings**.
  2. Set Smart App Control to **Evaluation** or **Off**.
  *(Alternatively, run the repository inside WSL or a cloud notebook environment).*

---

## 4. Pending Tasks and Near-Term Roadmap

- **Next Phase:** **Prompt 02 — Raw dataset audit, exclusions, annotations, and verified analysis matrix.**
  - Blocked on resolving the local Smart App Control policy or choosing a containerized/WSL execution route.
  - Once unblocked: run `src/crc_analyst/data_audit.py` to cross-tabulate `excluded` vs `to_exclude` and construct `data/processed/analysis_matrix.parquet`.
