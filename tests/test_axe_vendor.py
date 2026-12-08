import hashlib

from webqa.axe import AXE_PATH

PINNED_SHA256 = "29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c"


def test_axe_sha256_is_pinned():
    assert hashlib.sha256(AXE_PATH.read_bytes()).hexdigest() == PINNED_SHA256


def test_axe_version_in_first_line():
    first = AXE_PATH.read_text(encoding="utf-8").splitlines()[0]
    assert "axe v4.14.1" in first
