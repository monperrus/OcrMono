#!/usr/bin/env python3
"""Generate an A4 page full of random base58 characters with a monospaced font."""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BASE58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--font", default="fonts/OcrMono.ttf")
    p.add_argument("--size", type=float, default=9.0, help="font size in pt")
    p.add_argument("--cols", type=int, default=0, help="characters per line (0 = fit to width)")
    p.add_argument("--margin", type=float, default=9.0, help="margin in mm")
    p.add_argument("--pdf", default="page.pdf")
    p.add_argument("--txt", default="page.txt")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    rng = random.Random(args.seed)

    pw, ph = A4  # points
    margin = args.margin * 72 / 25.4
    usable_w = pw - 2 * margin
    usable_h = ph - 2 * margin

    pdfmetrics.registerFont(TTFont("Mono", args.font))
    c = canvas.Canvas(args.pdf, pagesize=A4)
    c.setFont("Mono", args.size)
    leading = args.size * 1.2
    font_ascent = pdfmetrics.getAscent("Mono") * args.size / 1000
    font_descent = abs(pdfmetrics.getDescent("Mono")) * args.size / 1000
    step = max(leading, font_ascent + font_descent)
    char_w = pdfmetrics.stringWidth("M", "Mono", args.size)
    cols = args.cols if args.cols > 0 else max(1, int(usable_w // char_w))
    rows = int(usable_h // step)
    lines = []
    y = ph - margin - font_ascent
    for _ in range(rows):
        line = "".join(rng.choice(BASE58) for _ in range(cols))
        c.drawString(margin, y, line)
        lines.append(line)
        y -= step
    c.showPage()
    c.save()
    Path(args.txt).write_text("\n".join(lines) + "\n")
    chars = cols * rows
    print(f"font={Path(args.font).name} size={args.size}pt cols={cols} rows={rows} "
          f"chars={chars} ({chars * 58 // 64} bytes payload at base58 density)")


if __name__ == "__main__":
    main()
