"""Markdown, HTML and JSON reports. Every page value is untrusted and gets escaped."""

from __future__ import annotations

import dataclasses
import html
import json
from datetime import UTC, datetime

from webqa import AXE_VERSION, __version__
from webqa.models import SEVERITY_ORDER, PageResult

IMPACTS = ["critical", "serious", "moderate", "minor"]


def make_meta() -> dict:
    return {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "tool_version": __version__,
        "axe_version": AXE_VERSION,
    }


def _kb(result: PageResult) -> str:
    return f"{result.weight_bytes / 1024:.1f}"


def _axe_counts(result: PageResult) -> str:
    counts = {i: 0 for i in IMPACTS}
    for v in result.axe_violations:
        impact = v.get("impact")
        if impact in counts:
            counts[impact] += 1
    parts = [f"{counts[i]} {i}" for i in IMPACTS if counts[i]]
    return ", ".join(parts) if parts else "0"


def _summary_row(result: PageResult) -> list[str]:
    if result.error:
        return [result.url, "error", "-", "-", "-", "-", "-"]
    return [
        result.url,
        str(result.status),
        _kb(result),
        str(result.requests),
        str(result.h1_count),
        _axe_counts(result),
        str(len(result.findings)),
    ]


SUMMARY_HEADERS = [
    "URL",
    "HTTP status",
    "KB transferred",
    "Requests",
    "h1",
    "axe violations",
    "Own findings",
]


MATRIX_HEADERS = [
    "URL",
    "Title",
    "Description",
    "Canonical",
    "Open Graph",
    "One h1",
    "Image alt",
    "Reduced motion",
    "HTTP ok",
]
_MATRIX_CHECKS = [
    "title",
    "description",
    "canonical",
    "og",
    "h1",
    "alt",
    "reduced-motion",
    "http-status",
]


def check_matrix_row(result: PageResult) -> list[str]:
    """One row of the per-page check matrix: words only, derived from finding check names."""
    if result.error:
        return [result.url] + ["-"] * len(_MATRIX_CHECKS)
    failed = {f.check: f for f in result.findings}
    cells = []
    for name in _MATRIX_CHECKS:
        finding = failed.get(name)
        if finding is None:
            cells.append("pass")
        elif name == "reduced-motion" and finding.severity == "minor":
            cells.append("unknown")
        else:
            cells.append("fail")
    return [result.url, *cells]


def _targets(v: dict) -> list[str]:
    return [str(t) for t in (v.get("targets") or [])[:3]]


# ---------- Markdown ----------


def _md(value: object) -> str:
    text = str(value)
    text = text.replace("\\", "\\\\").replace("|", "\\|").replace("`", "\\`")
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return " ".join(text.split())


def _sorted_findings(result: PageResult):
    return sorted(
        result.findings,
        key=lambda f: -SEVERITY_ORDER.index(f.severity) if f.severity in SEVERITY_ORDER else 0,
    )


def to_markdown(results: list[PageResult], meta: dict) -> str:
    lines = [
        "# Web QA report",
        "",
        f"Generated {_md(meta['generated_at'])} by web-qa-checker {_md(meta['tool_version'])} "
        f"with axe-core {_md(meta['axe_version'])}.",
        "",
        "## Summary",
        "",
        "| " + " | ".join(SUMMARY_HEADERS) + " |",
        "|" + "---|" * len(SUMMARY_HEADERS),
    ]
    for r in results:
        lines.append("| " + " | ".join(_md(c) for c in _summary_row(r)) + " |")
    lines += [
        "",
        "## Checks per page",
        "",
        "| " + " | ".join(MATRIX_HEADERS) + " |",
        "|" + "---|" * len(MATRIX_HEADERS),
    ]
    for r in results:
        lines.append("| " + " | ".join(_md(c) for c in check_matrix_row(r)) + " |")
    for r in results:
        lines += ["", f"## {_md(r.url)}", ""]
        if r.error:
            lines.append(f"Could not load: {_md(r.error)}")
            continue
        if r.title:
            lines += [f"Title: {_md(r.title)}", ""]
        if not r.findings and not r.axe_violations:
            lines.append("No findings.")
            continue
        for f in _sorted_findings(r):
            detail = f" ({_md(f.detail)})" if f.detail else ""
            lines.append(f"- **{_md(f.severity)}**: {_md(f.message)}{detail}")
        for v in r.axe_violations:
            lines.append(
                f"- **{_md(v.get('impact'))}**: axe `{_md(v.get('id'))}`: {_md(v.get('help'))} "
                f"({_md(v.get('nodes'))} node(s)) {_md(v.get('help_url'))}"
                + (f" on: {', '.join(_md(t) for t in _targets(v))}" if _targets(v) else "")
            )
    return "\n".join(lines) + "\n"


# ---------- HTML ----------

_CSS = """
:root{--bg:#ffffff;--fg:#1a1a1a;--link:#0b57d0;--line:#767676}
@media (prefers-color-scheme: dark){
:root{--bg:#121212;--fg:#f0f0f0;--link:#8ab4f8;--line:#9a9a9a}
}
body{margin:0;background:var(--bg);color:var(--fg);
font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.5}
main{max-width:64rem;margin:0 auto;padding:1rem}
a{color:var(--link)}
.table-wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%}
caption{text-align:left;font-weight:bold;padding:0.5rem 0}
th,td{border:1px solid var(--line);padding:0.4rem 0.6rem;text-align:left;vertical-align:top}
li{margin-bottom:0.4rem}
"""


def _h(value: object) -> str:
    return html.escape(str(value), quote=True)


def to_html(results: list[PageResult], meta: dict) -> str:
    out = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta http-equiv="Content-Security-Policy" '
        "content=\"default-src 'none'; style-src 'unsafe-inline'\">",
        "<title>Web QA report</title>",
        f"<style>{_CSS}</style>",
        "</head>",
        "<body>",
        "<main>",
        "<h1>Web QA report</h1>",
        f"<p>Generated {_h(meta['generated_at'])} by web-qa-checker {_h(meta['tool_version'])} "
        f"with axe-core {_h(meta['axe_version'])}.</p>",
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Summary table">',
        "<table>",
        "<caption>Summary of checked pages</caption>",
        "<thead><tr>"
        + "".join(f'<th scope="col">{_h(c)}</th>' for c in SUMMARY_HEADERS)
        + "</tr></thead>",
        "<tbody>",
    ]
    for r in results:
        out.append("<tr>" + "".join(f"<td>{_h(c)}</td>" for c in _summary_row(r)) + "</tr>")
    out += ["</tbody>", "</table>", "</div>"]
    out += [
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Checks table">',
        "<table>",
        "<caption>Checks per page</caption>",
        "<thead><tr>"
        + "".join(f'<th scope="col">{_h(c)}</th>' for c in MATRIX_HEADERS)
        + "</tr></thead>",
        "<tbody>",
    ]
    for r in results:
        out.append("<tr>" + "".join(f"<td>{_h(c)}</td>" for c in check_matrix_row(r)) + "</tr>")
    out += ["</tbody>", "</table>", "</div>"]
    for r in results:
        out.append(f"<h2>{_h(r.url)}</h2>")
        if r.error:
            out.append(f"<p>Could not load: {_h(r.error)}</p>")
            continue
        if r.title:
            out.append(f"<p>Title: {_h(r.title)}</p>")
        if not r.findings and not r.axe_violations:
            out.append("<p>No findings.</p>")
            continue
        out.append("<ul>")
        for f in _sorted_findings(r):
            detail = f" ({_h(f.detail)})" if f.detail else ""
            out.append(f"<li><strong>{_h(f.severity)}</strong>: {_h(f.message)}{detail}</li>")
        for v in r.axe_violations:
            link = f'<a href="{_h(v.get("help_url", ""))}" rel="noopener">{_h(v.get("id"))}</a>'
            out.append(
                f"<li><strong>{_h(v.get('impact'))}</strong>: axe {link}: {_h(v.get('help'))} "
                f"({_h(v.get('nodes'))} node(s))"
                + (f" on: {', '.join(_h(t) for t in _targets(v))}" if _targets(v) else "")
                + "</li>"
            )
        out.append("</ul>")
    out += ["</main>", "</body>", "</html>"]
    return "\n".join(out) + "\n"


# ---------- JSON ----------


def to_json(results: list[PageResult], meta: dict) -> str:
    payload = {"meta": meta, "results": [dataclasses.asdict(r) for r in results]}
    return json.dumps(payload, indent=2, ensure_ascii=False)
