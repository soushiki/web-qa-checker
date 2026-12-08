import pytest

from webqa.cli import run


@pytest.mark.browser
def test_good_page_exit_0_and_files(site_url, tmp_path):
    out = tmp_path / "rep" / "nested"
    assert run([f"{site_url}/good.html", "-o", str(out)]) == 0
    for name in ("report.md", "report.html", "report.json"):
        assert (out / name).is_file()


@pytest.mark.browser
def test_bad_page_fail_on_serious_exit_1(site_url, tmp_path):
    assert run([f"{site_url}/bad.html", "--fail-on", "serious", "-o", str(tmp_path)]) == 1


@pytest.mark.browser
def test_bad_page_without_fail_on_exit_0(site_url, tmp_path):
    assert run([f"{site_url}/bad.html", "-o", str(tmp_path)]) == 0


def test_bad_scheme_exit_2():
    assert run(["ftp://x"]) == 2


def test_no_urls_exit_2():
    assert run([]) == 2


@pytest.mark.browser
def test_urls_file_with_comments(site_url, tmp_path):
    f = tmp_path / "urls.txt"
    f.write_text(f"# comment\n\n{site_url}/good.html\n  # another\n", encoding="utf-8")
    out = tmp_path / "out"
    assert run(["-f", str(f), "-o", str(out)]) == 0
    assert (out / "report.json").is_file()
    assert (out / "report.json").read_text(encoding="utf-8").count('"url"') == 1


@pytest.mark.browser
def test_all_urls_failing_exit_2(tmp_path):
    assert run(["http://127.0.0.1:9/", "-o", str(tmp_path), "--timeout", "5"]) == 2
