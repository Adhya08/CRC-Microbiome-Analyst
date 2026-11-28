"""Unit tests for Stage A calibration, Youden threshold selection, and lock schema."""

import numpy as np
import pytest

from crc_analyst.models.calibration import compute_calibration_metrics, find_optimal_youden_threshold


def test_find_optimal_youden_threshold():
    """Verify Youden J threshold selection accurately identifies separation threshold."""
    # Perfect separation: 0s have prob 0.2, 1s have prob 0.8
    y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.15, 0.25, 0.75, 0.85, 0.8, 0.9])

    best_thresh, best_j, sens, spec = find_optimal_youden_threshold(y_true, y_prob)
    assert 0.3 <= best_thresh <= 0.7
    assert best_j == 1.0
    assert sens == 1.0
    assert spec == 1.0


def test_compute_calibration_metrics():
    """Verify Brier score and ECE computation."""
    y_true = np.array([0, 1])
    y_prob = np.array([0.0, 1.0])

    m = compute_calibration_metrics(y_true, y_prob)
    assert m["brier_score"] == 0.0
    assert m["ece"] == 0.0

    y_uncal = np.array([0.5, 0.5])
    m_uncal = compute_calibration_metrics(y_true, y_uncal)
    assert m_uncal["brier_score"] == 0.25
