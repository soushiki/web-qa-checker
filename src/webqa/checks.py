"""Pure analysis functions: no browser needed."""

from __future__ import annotations

import re

from webqa.models import Finding

_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_REDUCED = re.compile(r"@media[^{]*prefers-reduced-motion", re.IGNORECASE)


def css_has_reduced_motion(text: str) -> bool:
    """True when the CSS text has an @media rule for prefers-reduced-motion."""
    return bool(_REDUCED.search(_COMMENT.sub("", text)))


def analyse_head(data: dict, unreadable_unfetched: bool = False) -> list[Finding]:
    """Turn the data from extract.js into own findings.

    unreadable_unfetched: some stylesheets could not be read and could not be fetched
    either, so a missing reduced-motion rule is "unknown" and not proven.
    """
    findings: list[Finding] = []
    if not data.get("title"):
        findings.append(Finding("title", "serious", "Page has no title element."))
    if not data.get("description"):
        findings.append(Finding("description", "moderate", "Page has no meta description."))
    if not data.get("canonical"):
        findings.append(Finding("canonical", "minor", "Page has no canonical link."))

    og = data.get("og") or {}
    missing = [f"og:{k}" for k in ("title", "description", "image") if not og.get(k)]
    if missing:
        findings.append(
            Finding("og", "minor", "Missing Open Graph tags: " + ", ".join(missing) + ".")
        )

    h1 = data.get("h1_count", 0)
    if h1 == 0:
        findings.append(Finding("h1", "serious", "Page has no h1."))
    elif h1 > 1:
        vis = data.get("h1_visible")
        shown = f" ({vis} visible)" if vis is not None else ""
        msg = f"Page has {h1} h1 elements{shown} (expected 1)."
        findings.append(Finding("h1", "moderate", msg))

    no_alt = data.get("img_no_alt_count", 0)
    if no_alt:
        srcs = list(data.get("img_no_alt") or [])[:5]
        findings.append(
            Finding(
                "alt",
                "serious",
                f"{no_alt} image(s) without alt attribute.",
                detail=", ".join(srcs),
            )
        )

    if not data.get("reduced_motion"):
        if unreadable_unfetched:
            findings.append(
                Finding(
                    "reduced-motion",
                    "minor",
                    "Reduced-motion support unknown: some stylesheets could not be read.",
                )
            )
        else:
            findings.append(
                Finding(
                    "reduced-motion",
                    "moderate",
                    "No prefers-reduced-motion rule found in the stylesheets.",
                )
            )
    return findings
