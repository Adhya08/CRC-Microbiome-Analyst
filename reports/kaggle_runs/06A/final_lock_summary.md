# Prompt 06 Stage A: Final Model Lock & Calibration Summary

**Date:** 2026-11-28 16:24:34 UTC
**Status:** STAGE A FROZEN — LOCKED AND READY FOR STAGE B

## 1. Selected Model & Fitting Policy
- **Selected Model:** Model A (Microbiome L1 Logistic Regression on 2,543 MSP abundance features)
- **Fitting Policy:** Pipeline refit on all 1,562 development samples with frozen hyperparameters ($C=0.5$, SAGA, L1).
- **Model SHA-256:** `6017f244f5df045cf260c5e7444bc258a931d68b15928a31b6cd74c8f37f0ef3`

## 2. Calibration Analysis
- **Chosen Calibration Method:** `sigmoid`
- **Uncalibrated Brier Score:** 0.2591 (ECE: 0.1725)
- **Sigmoid (Platt) Brier Score:** 0.2106 (ECE: 0.0918)
- **Isotonic Brier Score:** 0.2051 (ECE: 0.0774)

## 3. Threshold & Abstention Policy
- **Optimal Decision Threshold:** `0.475` (selected by maximizing Youden J: 0.4068)
- **Development Sensitivity at Threshold:** 0.6080
- **Development Specificity at Threshold:** 0.7988
- **Abstention Band:** `[0.425, 0.525]`
- **Expected Inconclusive Rate:** 31.6%
- **Answered Accuracy:** 75.0%

## 4. Hash Chain & Provenance
- **Split Manifest SHA-256:** `32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`
- **Analysis Matrix SHA-256:** `3c5796f888943eead80281e9008decf7ee239f2a4bee6b560710079d24e4d2b2`
- **Lock File Path:** `configs/final_model_lock.yaml`

> [!IMPORTANT]
> **MANDATORY REVIEW GATE STOP:** Stage A is frozen. All hyperparameters, calibrators, and decision thresholds are cryptographically locked.
> The test partition remains 100% locked under `reports/test_lock.json`. Do NOT open or evaluate test samples until explicit authorization is given.