# Environment and Hardware Audit Report — environment_report.md

**Phase:** Prompt 01 (Workspace, Environment, Architecture and Reproducibility)  
**Date:** 2026-11-28  
**Host System:** Local Windows Workstation  
**Author:** Antigravity  

---

## 1. Operating System and Host Environment

| Parameter | Observed Fact |
| :--- | :--- |
| **Operating System** | Microsoft Windows 11 Pro |
| **OS Build / Version** | 10.0.26300 |
| **Platform Architecture** | 64-bit AMD64 (x86_64) |
| **Shell Environment** | PowerShell (Windows Terminal) |
| **Git Installed** | Yes (`git version 2.47.1.windows.1`) |
| **Repository Root** | `C:\Users\adhya\Documents\CRC-Microbiome-Analyst` |

---

## 2. Hardware Resources (Observed Facts)

| Resource | Value | Status / Adequacy |
| :--- | :--- | :--- |
| **CPU Model** | 11th Gen Intel(R) Core(TM) i5-1145G7 @ 2.60GHz | Physical Host |
| **Physical CPU Cores** | 4 Cores | Adequate for parallel CV |
| **Logical Processors (Threads)** | 8 Threads | Used for multi-threaded scikit-learn |
| **Total System RAM** | 16,509,732 KB (~16.0 GB) | Ample for ~2,340 samples × 2,543 features |
| **Free Physical Memory** | ~2.6 GB available at baseline | Checked |
| **Storage Volume (Drive C:)** | Total: ~473.8 GB; Used: ~296.2 GB; **Free: ~177.6 GB** | Ample disk space for datasets and artifacts |
| **GPU Acceleration** | None (CPU-only execution per scientific constraints) | Compliant: No GPU libraries installed |

---

## 3. Python Runtime and Virtual Environment

| Parameter | Configuration |
| :--- | :--- |
| **Primary Stable Python** | Python 3.13.12 (`C:\Users\adhya\AppData\Local\Programs\Python\Python313\python.exe`) |
| **Bleeding-Edge Python** | Python 3.14.3 (`C:\Python314\python.exe`) |
| **Virtual Environment Path** | `C:\Users\adhya\Documents\CRC-Microbiome-Analyst\.venv` (Recreated with Python 3.13.12) |
| **Package Installer** | `pip 25.3` |
| **Network Access** | Verified active (PyPI wheel index accessible) |
| **Package Mode** | Editable install (`pip install -e .` -> `crc-analyst==0.1.0.dev0`) |

---

## 4. Raw Dataset Files Located and Protected

All three canonical source dataset files have been located, copied into `data/raw/`, and set to **Read-Only** attribute:

| File Name | Size (Bytes) | SHA-256 Checksum | Read-Only |
| :--- | :--- | :--- | :--- |
| `metadata_2340_CRC_cohort_20240704.xlsx` | 513,091 | `f32549406bb835d21a2eb0fcb959e0158de5c85c33045cfb05dd89a53a1750c4` | True |
| `species_signal_2340_CRC_cohort_20240322.tsv` | 23,411,800 | `dcfc766c0ec6479b53995c772e9fef736bb6aafb6a77ee2fd725ebc7b55c0342` | True |
| `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` | 745,705 | `06ad81f0fc84acb3e7f97ed829bfd3e52f73f6b857341c4c07c5abbe51b71d4d` | True |

Cryptographic manifest generated at `data/raw_manifest/checksums.json`.

---

## 5. Security Policy Audit & Environmental Blocker (CRITICAL FINDING)

During package verification, an environmental security policy blocker was identified on this Windows 11 workstation:

- **Security Feature:** Windows Defender Application Control (WDAC) / Smart App Control (SAC) is active in **Enforced** mode:
  - `UsermodeCodeIntegrityPolicyEnforcementStatus: 2` (Enforced)
  - `VerifiedAndReputablePolicyState: 1` (Smart App Control: ON)
- **Observed Behavior:**
  - Python scripts executing pure Python code run normally without restriction.
  - When loading binary C-extensions (`.pyd` files installed from standard PyPI wheels for packages such as `numpy.random`, `pandas`, `scipy`, `scikit-learn`), the Windows kernel Code Integrity policy blocks execution:
    ```text
    ImportError: DLL load failed while importing bit_generator: An Application Control policy has blocked this file.
    ```
- **Root Cause:** Standard open-source binary wheels distributed on PyPI are not Authenticode code-signed with a commercial/Microsoft certificate (`Get-AuthenticodeSignature` returns `Status: NotSigned`). Smart App Control in Enforced mode prohibits loading unsigned DLLs into user processes.
- **Remediation Options for User:**
  1. **Option A (Recommended for Local Dev):** In Windows Security $\rightarrow$ **App & browser control** $\rightarrow$ **Smart App Control settings**, switch Smart App Control to **Evaluation** or **Off**. (Note: As an autonomous agent, I cannot alter system security policies directly).
  2. **Option B (WSL Environment):** Install and run in Windows Subsystem for Linux (`wsl --install`), which runs an isolated Linux kernel exempt from Windows WDAC user-mode policies.
  3. **Option C (Pure Python / Managed Cloud Execution):** Execute training and data processing via cloud notebooks (such as Kaggle or Google Colab) using the exact same reproducible manifests and configs established here.
