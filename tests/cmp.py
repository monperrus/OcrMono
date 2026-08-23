#!/usr/bin/env python3
"""Compare GOCR output against ground truth; report per-line and char errors."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

orig = Path(sys.argv[1]).read_text().rstrip("\n").split("\n")
out = Path(sys.argv[2]).read_text().rstrip("\n").split("\n")
out = [l for l in out if l.strip()]
n = min(len(orig), len(out))
badl = [i for i in range(n) if orig[i] != out[i].replace(" ", "")]
pairs: Counter = Counter()
badc = 0
for i in range(n):
    o, r = orig[i], out[i].replace(" ", "")
    if len(o) != len(r):
        continue  # line with structural damage, counted as indel below
    for x, y in zip(o, r):
        if x != y:
            pairs[(x, y)] += 1
            badc += 1
indel = sum(1 for i in range(n) if len(orig[i]) != len(out[i].replace(" ", "")))
total = sum(len(l) for l in orig[:n])
print(f"lines {len(out)}/{len(orig)} bad_lines {len(badl)} bad_chars {badc} "
      f"CER {badc/total:.5f} ({badc}/{total}) indel_lines {indel}")
if len(sys.argv) > 3 and sys.argv[3] == "-v":
    for i in badl[:10]:
        print(f"line {i}:")
        print("  orig:", orig[i])
        print("  out :", out[i])
    print("confusions:", pairs.most_common(20))
