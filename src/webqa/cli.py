"""Command line entry point."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from urllib.parse import urlparse

from webqa.models import SEVERITY_ORDER, PageResult, severity_rank
from webqa.report import make_meta, to_html, to_json, to_markdown
from webqa.runner import check_urls


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="webqa", description="Check web pages for QA problems.")
    p.add_argument("urls", nargs="*", help="http(s) URLs to check")
    p.add_argument("-f", "--file", help="text file with one URL per line (# comments)")
    p.add_argument("-o", "--output", default="reports", help="output folder (default: reports)")
    p.add_argument("--concurrency", type=int, default=3, help="pages in parallel (default 3)")
    p.add_argument("--timeout", type=float, default=30, help="seconds per page (default 30)")
    p.add_argument(
        "--fail-on",
        choices=["none", *SEVERITY_ORDER],
        default="none",
        help="exit 1 when a finding is at or above this severity",
    )
    return p


def _read_url_file(path: str) -> list[str]:
    urls = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


def _valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _exceeds(results: list[PageResult], fail_on: str) -> bool:
    if fail_on == "none":
        return False
    limit = severity_rank(fail_on)
    for r in results:
        for f in r.findings:
            if severity_rank(f.severity) >= limit:
                return True
        for v in r.axe_violations:
            if severity_rank(v.get("impact")) >= limit:
                return True
    return False


def _summary_line(r: PageResult) -> str:
    if r.error:
        return f"{r.url}: ERROR {r.error}"
    return (
        f"{r.url}: status {r.status}, {r.weight_bytes / 1024:.1f} KB, {r.requests} requests, "
        f"{len(r.findings)} findings, {len(r.axe_violations)} axe violations"
    )


def run(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    urls = list(args.urls)
    if args.file:
        try:
            urls += _read_url_file(args.file)
        except OSError as exc:
            print(f"webqa: cannot read {args.file}: {exc}", file=sys.stderr)
            return 2
    if not urls:
        print("webqa: no URLs given (use arguments or -f FILE).", file=sys.stderr)
        return 2
    bad = [u for u in urls if not _valid_url(u)]
    if bad:
        print(f"webqa: only http and https URLs are allowed: {', '.join(bad)}", file=sys.stderr)
        return 2
    if args.concurrency < 1 or args.timeout <= 0:
        print("webqa: --concurrency and --timeout must be positive.", file=sys.stderr)
        return 2

    results = asyncio.run(
        check_urls(urls, concurrency=args.concurrency, timeout_ms=int(args.timeout * 1000))
    )

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    meta = make_meta()
    files = {
        "report.md": to_markdown(results, meta),
        "report.html": to_html(results, meta),
        "report.json": to_json(results, meta),
    }
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")

    for r in results:
        print(_summary_line(r))
    for name in files:
        print(f"Wrote {out / name}")

    if all(r.error for r in results):
        return 2
    return 1 if _exceeds(results, args.fail_on) else 0


def main() -> None:
    sys.exit(run(sys.argv[1:]))
