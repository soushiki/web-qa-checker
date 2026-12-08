"""Data classes shared by the checker modules."""

from __future__ import annotations

from dataclasses import dataclass, field

SEVERITY_ORDER = ["minor", "moderate", "serious", "critical"]


def severity_rank(severity: str | None) -> int:
    """Return 0..3 for known severities, -1 for anything else."""
    if severity in SEVERITY_ORDER:
        return SEVERITY_ORDER.index(severity)
    return -1


@dataclass
class Finding:
    check: str
    severity: str
    message: str
    detail: str = ""


@dataclass
class PageResult:
    url: str
    final_url: str = ""
    status: int | None = None
    title: str = ""
    weight_bytes: int = 0
    requests: int = 0
    h1_count: int = 0
    findings: list[Finding] = field(default_factory=list)
    axe_violations: list[dict] = field(default_factory=list)
    error: str = ""
