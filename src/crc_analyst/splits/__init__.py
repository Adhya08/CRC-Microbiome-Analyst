"""Splits and evaluation package for CRC Analyst."""

from crc_analyst.splits.generator import (
    compute_split_diagnostics,
    generate_split_manifest,
)
from crc_analyst.splits.grouping import (
    assign_participant_groups,
    build_group_id,
    get_primary_eligible_cohort,
)
from crc_analyst.splits.loader import (
    load_development_data,
    load_split_manifest,
    load_test_data,
)
from crc_analyst.splits.near_duplicates import (
    compute_pairwise_cosine_similarity,
    scan_near_duplicate_profiles,
)
from crc_analyst.splits.test_lock import (
    TestPartitionLockedError,
    assert_test_unlocked,
    get_lock_status,
    is_test_locked,
    relock_test_partition,
    unlock_test_partition,
)

__all__ = [
    "build_group_id",
    "assign_participant_groups",
    "get_primary_eligible_cohort",
    "generate_split_manifest",
    "compute_split_diagnostics",
    "load_split_manifest",
    "load_development_data",
    "load_test_data",
    "compute_pairwise_cosine_similarity",
    "scan_near_duplicate_profiles",
    "TestPartitionLockedError",
    "get_lock_status",
    "is_test_locked",
    "assert_test_unlocked",
    "unlock_test_partition",
    "relock_test_partition",
]
