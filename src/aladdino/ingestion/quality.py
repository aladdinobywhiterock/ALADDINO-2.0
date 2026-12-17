"""DEV-021 — Statuts de qualite d'ingestion (roadmap §5.7)."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class QualityStatus(str, Enum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    STALE = "STALE"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"


@dataclass(frozen=True)
class QualityReport:
    source: str
    status: QualityStatus
    expected_count: int | None
    actual_count: int
    errors: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()

    def is_usable(self) -> bool:
        return self.status is QualityStatus.COMPLETE

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "status": self.status.value,
            "expected_count": self.expected_count,
            "actual_count": self.actual_count,
            "errors": list(self.errors),
            "notes": list(self.notes),
        }


def assess_completeness(
    source: str,
    actual_count: int,
    expected_count: int | None,
    errors: tuple[str, ...] = (),
) -> QualityReport:
    if errors:
        return QualityReport(
            source=source,
            status=QualityStatus.INVALID,
            expected_count=expected_count,
            actual_count=actual_count,
            errors=errors,
        )
    if actual_count == 0:
        return QualityReport(
            source=source,
            status=QualityStatus.UNAVAILABLE,
            expected_count=expected_count,
            actual_count=actual_count,
        )
    if expected_count is None:
        return QualityReport(
            source=source,
            status=QualityStatus.COMPLETE,
            expected_count=None,
            actual_count=actual_count,
            notes=("expected_count non fourni",),
        )
    if actual_count < expected_count:
        return QualityReport(
            source=source,
            status=QualityStatus.PARTIAL,
            expected_count=expected_count,
            actual_count=actual_count,
        )
    return QualityReport(
        source=source,
        status=QualityStatus.COMPLETE,
        expected_count=expected_count,
        actual_count=actual_count,
    )