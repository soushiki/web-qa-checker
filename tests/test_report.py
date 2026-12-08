import json

from webqa.models import Finding, PageResult
from webqa.report import check_matrix_row, to_html, to_json, to_markdown

META = {
    "generated_at": "2026-12-08T00:00:00+00:00",
    "tool_version": "0.1.0",
    "axe_version": "4.14.1",
}
EVIL = "<script>alert(1)</script>"


def evil_result():
    return PageResult(
        url="http://example.com/",
        final_url="http://example.com/",
        status=200,
        title=EVIL,
        weight_bytes=2048,
        requests=3,
        h1_count=1,
        findings=[Finding("x", "minor", f"{EVIL} a|b", detail="d|e")],
        axe_violations=[
            {
                "id": "color-contrast",
                "impact": "serious",
                "help": EVIL,
                "help_url": 'http://x/"><script>',
                "nodes": 1,
                "targets": ["p"],
            }
        ],
    )


def test_html_escapes_untrusted_values():
    out = to_html([evil_result()], META)
    assert "&lt;script&gt;" in out
    assert "<script" not in out
    assert out.startswith("<!doctype html>")
    assert 'rel="noopener"' in out


def test_markdown_escapes_pipe_and_html():
    out = to_markdown([evil_result()], META)
    assert "a\\|b" in out
    assert "<script" not in out


def test_json_round_trips():
    out = to_json([evil_result()], META)
    data = json.loads(out)
    assert data["meta"]["axe_version"] == "4.14.1"
    assert data["results"][0]["title"] == EVIL
    assert data["results"][0]["findings"][0]["severity"] == "minor"


def test_error_result_renders_could_not_load():
    r = PageResult(url="http://bad/", error="boom <b>")
    html_out = to_html([r], META)
    md_out = to_markdown([r], META)
    assert "Could not load: boom &lt;b&gt;" in html_out
    assert "Could not load" in md_out


def test_targets_are_escaped_in_both_formats():
    r = evil_result()
    r.axe_violations[0]["targets"] = ["main > <b>p|x</b>"]
    html_out = to_html([r], META)
    md_out = to_markdown([r], META)
    assert "on: main &gt; &lt;b&gt;p|x&lt;/b&gt;" in html_out
    assert "<b>" not in html_out
    assert r"on: main &gt; &lt;b&gt;p\|x&lt;/b&gt;" in md_out


def test_check_matrix_row_derivation():
    r = PageResult(
        url="u",
        findings=[
            Finding("title", "serious", "m"),
            Finding("reduced-motion", "minor", "unknown"),
            Finding("http-status", "serious", "m"),
        ],
    )
    assert check_matrix_row(r) == [
        "u",
        "fail",
        "pass",
        "pass",
        "pass",
        "pass",
        "pass",
        "unknown",
        "fail",
    ]
    r.findings[1] = Finding("reduced-motion", "moderate", "m")
    assert check_matrix_row(r)[7] == "fail"
    assert check_matrix_row(PageResult(url="e", error="x")) == ["e"] + ["-"] * 8


def test_matrix_table_in_both_reports():
    r = evil_result()
    assert "## Checks per page" in to_markdown([r], META)
    out = to_html([r], META)
    assert 'aria-label="Checks table"' in out
    assert "<caption>Checks per page</caption>" in out
