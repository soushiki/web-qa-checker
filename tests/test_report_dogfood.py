import asyncio
import uuid

import pytest

from webqa.report import make_meta, to_html
from webqa.runner import check_urls

pytestmark = pytest.mark.browser


def test_html_report_has_no_axe_violations(site_url, fixtures_dir):
    urls = [f"{site_url}/good.html", f"{site_url}/bad.html"]
    results = asyncio.run(check_urls(urls, timeout_ms=15000))
    name = f"_report_{uuid.uuid4().hex}.html"
    path = fixtures_dir / name
    try:
        path.write_text(to_html(results, make_meta()), encoding="utf-8")
        (report,) = asyncio.run(check_urls([f"{site_url}/{name}"], timeout_ms=15000))
        (dark,) = asyncio.run(
            check_urls([f"{site_url}/{name}"], timeout_ms=15000, color_scheme="dark")
        )
    finally:
        path.unlink(missing_ok=True)
    assert report.error == ""
    assert report.axe_violations == []
    assert dark.error == ""
    assert dark.axe_violations == []
