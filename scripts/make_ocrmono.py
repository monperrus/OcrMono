#!/usr/bin/env python3
"""Build OcrMono, a FreeMono fork for zero-error GOCR of base58 on paper.

Upstream: GNU FreeFont 20211204+svn4273 (Debian package fonts-freefont-ttf
20211204+svn4273-2), FreeMono.ttf. Any FreeMono.ttf release should work;
the exact version used to validate this build is pinned above.

Edits, driven by the measured GOCR confusion matrix (see README.md):
  - lowercase colliding with its uppercase: shrunk to 74-78% (top ~300/1000 em,
    far under the 611 cap line): o u c s z v x k p y w g
  - zero condensed to 78% width -> narrow oval vs round O
  - eight/nine shrunk to 94% to break the eszett / g ligature matches
  - j widened 110% (advance unchanged) -> reads as a dotted ascender, not J
Capitals are left untouched: enlarging them (104-110%) made GOCR misread
neighboring glyphs (Z->2, V->N, W->_) once they clipped toward the adjacent
cell at 400 DPI. Advance widths stay 600 everywhere, so column geometry is
pixel-identical to FreeMono.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

DEFAULT_SRC = "/usr/share/fonts/truetype/freefont/FreeMono.ttf"

LOWER_78 = ["o", "u", "c"]
LOWER_76 = ["s", "z", "v", "x", "k"]
LOWER_74 = ["p", "y", "w", "g"]
CAPS_UNCHANGED = ["O", "U", "C", "S", "Z", "V", "X", "K", "P", "Y", "W"]
ALL_WIDTH_600 = LOWER_78 + LOWER_76 + LOWER_74 + CAPS_UNCHANGED + [
    "j", "zero", "eight", "nine",
]


def build(src: Path, out: Path) -> None:
    lines = [f'Open("{src}");']
    for g in LOWER_78:
        lines.append(f'Select("{g}"); Scale(78,78,300,0);')
    for g in LOWER_76:
        lines.append(f'Select("{g}"); Scale(76,76,300,0);')
    for g in LOWER_74:
        lines.append(f'Select("{g}"); Scale(74,74,300,0);')
    lines.append('Select("j"); Scale(110,100,300,0);')
    lines.append('Select("zero"); Scale(78,100,300,0);')
    lines.append('Select("eight"); Scale(94,94,300,0);')
    lines.append('Select("nine"); Scale(94,94,300,0);')
    for g in ALL_WIDTH_600:  # Select() takes one glyph at a time
        lines.append(f'Select("{g}"); SetWidth(600);')
    lines.append('SetFontNames("OcrMono","OcrMono","OcrMono Regular","","OcrMono-Regular","");')
    out.parent.mkdir(parents=True, exist_ok=True)
    lines.append(f'Generate("{out}");')
    script = Path("/tmp/build_ocrmono.ff")
    script.write_text("\n".join(lines) + "\n")
    result = subprocess.run(
        ["fontforge", "-lang=ff", "-script", str(script)], capture_output=True, text=True
    )
    if result.returncode or not out.is_file() or out.stat().st_size == 0:
        sys.exit(f"fontforge failed: {result.stderr[-800:]}")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--src", default=DEFAULT_SRC, help="path to upstream FreeMono.ttf")
    p.add_argument("--out", default="fonts/OcrMono.ttf")
    args = p.parse_args()
    if not Path(args.src).is_file():
        sys.exit(f"source font not found: {args.src}\n"
                  f"install fonts-freefont-ttf, or pass --src /path/to/FreeMono.ttf")
    build(Path(args.src), Path(args.out))


if __name__ == "__main__":
    main()
