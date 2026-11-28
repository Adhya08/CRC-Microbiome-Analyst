# Changelog — CHANGELOG.md

All notable changes to the CRC Analyst project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned / Upcoming
- **Prompt 02:** Scientific data audit of MetaGenoPolis V16.0, exclusion flag cross-tabulation, and verified analysis matrix creation.
- **Prompt 03:** Participant/cohort-aware splits and cryptographic test-set lock implementation.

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
