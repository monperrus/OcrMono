#!/usr/bin/env python3
"""Generate N random base58 A4 pages, OCR each with GOCR, aggregate results.

Usage: run_gocr_batch.py N [size_pt] [start_seed] [font]
Writes pages/seed_<n>_{gt,ocr}.txt and prints running CER + confusion matrix.
"""
from __future__ import annotations

import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SIZE = sys.argv[2] if len(sys.argv) > 2 else "9"
SEED0 = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
FONT = sys.argv[4] if len(sys.argv) > 4 else str(HERE.parent / "fonts" / "OcrMono.ttf")
OUT = HERE / "pages"
OUT.mkdir(exist_ok=True)

agg: Counter = Counter()
tot = 0
for i in range(N):
    seed = SEED0 + i
    gt, ocr = OUT / f"seed_{seed}_gt.txt", OUT / f"seed_{seed}_ocr.txt"
    subprocess.run(
        ["python3", str(HERE / "gen.py"), "--font", FONT,
         "--size", SIZE, "--cols", "0", "--seed", str(seed),
         "--pdf", str(OUT / f"seed_{seed}.pdf"), "--txt", str(gt)],
        check=True, capture_output=True)
    subprocess.run(["pdftoppm", "-r", "400", "-gray", "-png",
                    str(OUT / f"seed_{seed}.pdf"), str(OUT / f"seed_{seed}")],
                   check=True, capture_output=True)
    subprocess.run(["convert", str(OUT / f"seed_{seed}-1.png"),
                    str(OUT / f"seed_{seed}.pgm")], check=True, capture_output=True)
    subprocess.run(["gocr", "-f", "UTF8", "-i", str(OUT / f"seed_{seed}.pgm"),
                    "-o", str(ocr)], check=True, capture_output=True)
    o = gt.read_text().rstrip("\n").split("\n")
    r = [l for l in ocr.read_text().rstrip("\n").split("\n") if l.strip()]
    sub: Counter = Counter()
    for a, b in zip(o, r):
        b = b.replace(" ", "")
        if len(a) == len(b):
            sub.update((x, y) for x, y in zip(a, b) if x != y)
    agg.update(sub)
    tot += sum(len(l) for l in o)
    print(f"seed {seed}: subs={sum(sub.values())} total={tot} "
          f"CER={sum(agg.values())/tot:.6f} top={sub.most_common(4)}", flush=True)
    for f in (OUT / f"seed_{seed}.pdf", OUT / f"seed_{seed}.pgm",
              OUT / f"seed_{seed}-1.png"):
        f.unlink(missing_ok=True)
print(f"FINAL: pages={N} chars={tot} subs={sum(agg.values())} "
      f"CER={sum(agg.values())/tot:.6f}")
print("confusions:", agg.most_common(30))
