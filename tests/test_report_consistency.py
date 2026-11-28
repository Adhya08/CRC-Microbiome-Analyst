"""Consistency and integrity tests across Prompt 02-R1 reports, CSVs, and JSON summaries."""

import csv
import json
from collections import defaultdict

import pytest

from crc_analyst.config import get_paths_config, resolve_path


@pytest.fixture(scope="module")
def report_paths():
    cfg = get_paths_config()
    rep_dir = resolve_path(cfg["reports"]["dir"])
    proc_dir = resolve_path(cfg["processed_data"]["dir"])
    return {
        "summary": rep_dir / "data_audit_summary.json",
        "cohort_csv": rep_dir / "cohort_class_distribution.csv",
        "demo_csv": rep_dir / "demographic_missingness.csv",
        "excl_reason_csv": rep_dir / "exclusion_reason_by_cohort.csv",
        "participant_csv": rep_dir / "participant_duplicates.csv",
        "report_md": rep_dir / "data_audit_report.md",
        "metadata_csv": proc_dir / "sample_metadata.csv",
        "matrix_parquet": proc_dir / "analysis_matrix.parquet",
    }


def test_cohort_csv_totals(report_paths):
    """Verify cohort_class_distribution.csv totals equal exact pre and post numbers."""
    with open(report_paths["cohort_csv"], "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 17  # 17 subcohorts
    pre_tot = sum(int(r["pre_total"]) for r in rows)
    pre_crc = sum(int(r["pre_crc"]) for r in rows)
    pre_h = sum(int(r["pre_healthy"]) for r in rows)
    pre_ad = sum(int(r["pre_adenoma"]) for r in rows)

    assert pre_tot == 2340
    assert pre_crc == 1001
    assert pre_h == 1128
    assert pre_ad == 211

    post_tot = sum(int(r["post_total"]) for r in rows)
    post_crc = sum(int(r["post_crc"]) for r in rows)
    post_h = sum(int(r["post_healthy"]) for r in rows)
    post_ad = sum(int(r["post_adenoma"]) for r in rows)

    assert post_tot == 2138
    assert post_crc == 897
    assert post_h == 1056
    assert post_ad == 185


def test_demographic_csv_totals(report_paths):
    """Verify demographic_missingness.csv totals equal 218 / 240 / 270."""
    with open(report_paths["demo_csv"], "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 15  # 15 study accessions
    tot_age = sum(int(r["missing_age_n"]) for r in rows)
    tot_gender = sum(int(r["missing_gender_n"]) for r in rows)
    tot_bmi = sum(int(r["missing_bmi_n"]) for r in rows)

    assert tot_age == 218
    assert tot_gender == 240
    assert tot_bmi == 270


def test_zero_sum_sample_excluded_from_eligible(report_paths):
    """Verify that no sample with zero abundance sum is in the eligible set."""
    with open(report_paths["summary"], "r", encoding="utf-8") as f:
        summary = json.load(f)

    zero_id = summary["abundance_metrics"]["zero_sum_sample_id"]
    assert zero_id == "SRS2267553"

    with open(report_paths["metadata_csv"], "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["sample"] == zero_id:
                assert r["to_exclude"].lower() == "yes"
                assert r["eligible_primary_proposed"] == "False"
                break
        else:
            pytest.fail(f"Zero sum sample {zero_id} not found in sample_metadata.csv")


def test_composite_key_uniqueness(report_paths):
    """Verify composite key study_accession + '_' + individual_id is unique except for the 28 longitudinal pairs."""
    with open(report_paths["metadata_csv"], "r", encoding="utf-8") as f:
        meta_rows = list(csv.DictReader(f))

    composite_map = defaultdict(list)
    for r in meta_rows:
        comp_key = f"{r['study_accession']}_{r['individual_id']}"
        composite_map[comp_key].append(r)

    repeated_comp = {k: v for k, v in composite_map.items() if len(v) > 1}
    # Exactly 28 composite keys repeat, each with exactly 2 records in PRJDB4176
    assert len(repeated_comp) == 28
    for comp_key, recs in repeated_comp.items():
        assert comp_key.startswith("PRJDB4176_")
        assert len(recs) == 2
        tps = {r["timepoint"] for r in recs}
        assert tps == {"t1", "t2"}
        # Both records are CRC
        classes = {r["class"] for r in recs}
        assert classes == {"CRC"}


def test_report_numbers_match_json(report_paths):
    """Verify that narrative report contains exact numbers matching summary JSON."""
    with open(report_paths["summary"], "r", encoding="utf-8") as f:
        summary = json.load(f)

    with open(report_paths["report_md"], "r", encoding="utf-8") as f:
        report_text = f.read()

    abund_m = summary["abundance_metrics"]
    elig_m = summary["eligible_cohort_metrics"]

    # Check key figures appear in report
    assert "2,340" in report_text or "2340" in report_text
    assert "2,543" in report_text or "2543" in report_text
    assert "1,953" in report_text or "1953" in report_text
    assert "897" in report_text
    assert "1,056" in report_text or "1056" in report_text
    assert "185" in report_text
    assert "SRS2267553" in report_text
    assert f"{elig_m['sample_sum_median']:.9f}" in report_text
    assert f"{abund_m['sample_sum_median']:.9f}" in report_text
    assert "0.000000000318" in report_text
