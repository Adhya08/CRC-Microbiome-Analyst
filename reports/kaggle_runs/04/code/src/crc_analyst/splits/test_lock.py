"""Software Test Lock for CRC Analyst.

Enforces strict physical and programmatic separation of the locked final test partition
until formal human and Claude authorization at Prompt 06 Stage B.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from crc_analyst.config import REPO_ROOT

DEFAULT_LOCK_PATH = REPO_ROOT / "reports" / "test_lock.json"


class TestPartitionLockedError(PermissionError):
    """Raised when an attempt is made to access the locked test partition without explicit unlock."""
    __test__ = False  # Prevent pytest from treating this exception as a test suite



def get_lock_status(lock_path: Path | str | None = None) -> dict[str, Any]:
    """Read the current status of the test partition lock."""
    p = Path(lock_path) if lock_path else DEFAULT_LOCK_PATH
    if not p.exists():
        # Default state: strictly LOCKED
        return {
            "locked": True,
            "phase": "03-K",
            "reason": "Initial lock established in Prompt 03-K. Access prohibited until Prompt 06 Stage B.",
            "unlocked_at": None,
            "unlocked_by": None,
            "unlock_history": [],
        }
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def is_test_locked(lock_path: Path | str | None = None) -> bool:
    """Return True if test partition is currently locked, False otherwise."""
    status = get_lock_status(lock_path)
    return bool(status.get("locked", True))


def assert_test_unlocked(lock_path: Path | str | None = None) -> None:
    """Assert that the test partition has been unlocked.
    
    Raises:
        TestPartitionLockedError: If the test partition is locked.
    """
    if is_test_locked(lock_path):
        raise TestPartitionLockedError(
            "ACCESS DENIED: Final test partition is strictly LOCKED per Prompt 06 Stage B protocol. "
            "Call unlock_test_partition(reason, authorized_by) with an explicit authorized audit reason to access."
        )


def unlock_test_partition(
    reason: str,
    authorized_by: str = "operator",
    lock_path: Path | str | None = None,
) -> dict[str, Any]:
    """Explicitly unlock the final test partition for formal evaluation.
    
    Appends an audit record to reports/test_lock.json and updates lock status.
    """
    if not reason or len(reason.strip()) < 10:
        raise ValueError("A substantial, auditable reason (at least 10 chars) must be provided to unlock the test set.")

    p = Path(lock_path) if lock_path else DEFAULT_LOCK_PATH
    p.parent.mkdir(parents=True, exist_ok=True)

    status = get_lock_status(p)
    history = status.get("unlock_history", [])

    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    record = {
        "timestamp": timestamp,
        "authorized_by": authorized_by,
        "reason": reason.strip(),
    }
    history.append(record)

    status["locked"] = False
    status["unlocked_at"] = timestamp
    status["unlocked_by"] = authorized_by
    status["reason"] = reason.strip()
    status["unlock_history"] = history

    with open(p, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)

    return status


def relock_test_partition(
    reason: str = "Re-establishing lock",
    lock_path: Path | str | None = None,
) -> dict[str, Any]:
    """Re-lock the test partition."""
    p = Path(lock_path) if lock_path else DEFAULT_LOCK_PATH
    p.parent.mkdir(parents=True, exist_ok=True)

    status = get_lock_status(p)
    status["locked"] = True
    status["relocked_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    status["relocked_reason"] = reason

    with open(p, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)

    return status
