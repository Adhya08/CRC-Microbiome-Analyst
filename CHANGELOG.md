# Changelog — CHANGELOG.md

All notable changes to the CRC Analyst project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned / Upcoming
- **Prompt 03:** Participant/cohort-aware splits and cryptographic test-set lock implementation (gated on Claude acceptance of Prompt 02 audit).

---

## [0.2.0-dev] - 2026-11-28

### Added (Prompt 02: Scientific Data Audit & Verified Analysis Matrix)
- Implemented reusable data audit engine `src/crc_analyst/data_audit.py` to audit metadata, abundance signals, and annotations.
- Generated processed analysis matrix in Parquet format: `data/processed/analysis_matrix.parquet` (2,340 samples × 2,543 MSPs, 0 NaN/Inf/negatives, 89.80% zeros).
- Generated aligned metadata tables: `data/processed/sample_metadata.csv` (with `target_binary`, `is_adenoma`, `eligible_primary_proposed`), `data/processed/adenoma_metadata.csv` (211 isolated adenomas), and `data/processed/feature_annotations.csv` (2,543 GTDB r220 annotations).
- Verified exact 100% joins between sample IDs (2,340 samples) and MSP IDs (2,543 features) across all files (0 diff).
- Cross-tabulated exclusion flags: confirmed 105 `excluded` contamination samples are a strict subset of 202 `to_exclude` samples; resolved the 104 vs 105 legend documentation discrepancy.
- Verified primary binary analysis cohort count: exactly 1,953 samples (897 CRC, 1,056 Healthy) under `to_exclude` filter.
- Discovered and differentiated participant duplicate types: 28 true longitudinal timepoint pairs (`t1`/`t2` in PRJDB4176, where `t2` is excluded) vs 18 cross-study local ID collisions requiring a composite participant key (`study_accession + "_" + individual_id`).
- Identified and alerted on critical single-class cohort confounding in India (`PRJNA397112` 74 healthy vs `PRJNA531273` 11 CRC).
- Quantified demographic missingness across cohorts: Age 218 (9.3%), Gender 240 (10.3%), BMI 270 (11.5%).
- Verified abundance measurement semantics: Meteor mean normalized gene coverage signal across 100 core marker genes per MSP (non-negative continuous floats, median sample sum ~0.00020).
- Published four diagnostic figures in `reports/figures/`: `cohort_class_distribution.png`, `sample_sums_distribution.png`, `feature_prevalence_distribution.png`, `demographic_missingness.png`.
- Authored comprehensive audit reports: `reports/data_audit_report.md` and machine-readable `reports/data_audit_summary.json`.
- Implemented executed Jupyter exploration notebook: `notebooks/01_data_audit.ipynb`.
- Implemented and passed automated test suite: `tests/test_data_integrity.py` (8/8 passed).

---

## [0.1.0-dev] - 2026-11-28

### Added (Prompt 01: Workspace, Environment, Architecture & Reproducibility)
- Configured Python 3.13.12 virtual environment at `.venv` with editable package installation (`pip install -e .` -> `crc-analyst==0.1.0.dev0`).
- Generated pinned dependencies manifests: `requirements.txt` (runtime) and `requirements-dev.txt` (test/lint).
- Established full package directory skeleton under `src/crc_analyst/` with 10 subpackages: `data`, `splits`, `models`, `xai`, `inference`, `agent`, `symptoms`, `content`, `report`, `assistant`.
- Created centralized paths configuration: `configs/paths.yaml` and config loader `src/crc_analyst/config.py` with `GLOBAL_SEED=42`.
- Located and protected all 3 raw source dataset files in `data/raw/` with filesystem read-only permissions.
- Generated cryptographic SHA-256 raw file manifest: `data/raw_manifest/checksums.json`.
- Implemented environment verification CLI `scripts/check_env.py` and unit tests `tests/test_environment.py`.
- Formatted and linted code: `ruff check src/ tests/ scripts/` passed with 0 errors.
- Documented hardware and OS environment in `reports/environment_report.md`.
- Documented ADR `D-013`: Recorded environmental blocker regarding Windows 11 Smart App Control (SAC) policy blocking unsigned PyPI binary C-extension DLLs.

### Added (Prompt 00: Governance and Specification Setup)
- Created the foundational documentation-first governance and specification suite at the repository root:
  - `PRD.md`, `AGENTS.md`, `DESIGN.md`, `ARCHITECTURE.md`, `RULES.md`, `MEMORY.md`, `DECISIONS.md`, `TASKS.md`, `DATA_CARD.md`, `MODEL_CARD.md`, `TESTING.md`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `.env.example`, `.gitignore`, `robots.txt`.
- Initialized local Git repository (`git init`) and checkpoint commit `323acab`.
- Verified native Antigravity workspace rule mechanism: `AGENTS.md` is discovered natively as an always-on directory rule.
