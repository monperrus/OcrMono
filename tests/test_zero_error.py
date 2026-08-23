"""CI regression test: GOCR must read OcrMono with zero substitutions.

Runs a small batch (kept short for CI wall-clock); the README's
1,051,200-character claim is validated by the full run_gocr_batch.py,
not by this test.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
FONT = HERE.parent / "fonts" / "OcrMono.ttf"

pytestmark = pytest.mark.skipif(
    shutil.which("gocr") is None or shutil.which("pdftoppm") is None or shutil.which("convert") is None,
    reason="requires gocr, pdftoppm and convert (poppler-utils, imagemagick) on PATH",
)


def test_zero_substitutions_over_small_batch() -> None:
    assert FONT.is_file(), f"{FONT} missing; run scripts/make_ocrmono.py first"
    result = subprocess.run(
        [sys.executable, str(HERE / "run_gocr_batch.py"), "3", "9", "9000", str(FONT)],
        check=True, capture_output=True, text=True,
    )
    final = [l for l in result.stdout.splitlines() if l.startswith("FINAL:")][-1]
    assert "subs=0" in final, final
