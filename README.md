# OcrMono

A fork of [GNU FreeMono](https://www.gnu.org/software/freefont/) tuned so that
[GOCR](https://sourceforge.net/projects/gocr/) reads base58 text on paper with
**zero errors**: 1,051,200 random base58 characters, 0 substitutions, 0
insertions/deletions, over 144 independently-generated A4 pages at 9 pt / 400
DPI.

Full writeup: [OcrMono: designing a font for perfect OCR of base58](https://www.monperrus.net/martin/perfect-ocr-base58)
(part of a series starting with [How to get perfect OCR of digital data with 100% accuracy?](https://www.monperrus.net/martin/perfect-ocr-digital-data))

## Why

Printing digital data (crypto keys, seed phrases, backup tokens) on paper is
a durable offline storage format — if it can be scanned back with 100%
accuracy. FreeMono, GOCR's best-performing font for base58 (58-symbol
Bitcoin alphabet: no `0 O I l`), still has a residual 0.065% CER at 9 pt/400
DPI. All of it traces to one glyph: lowercase `o` and uppercase `O`/digit `0`
differ by only 7 pixels of vertical extent at this size, which GOCR's
template matcher folds together.

OcrMono fixes this directly in the font, instead of adding checksums or
picking a different alphabet:

- Lowercase letters that collide with their uppercase counterpart (`o u c s
  z v x k p y w g`) are scaled to 74-78% around their center of gravity, so
  their tops sit ~230/1000 em below the cap line — unmissable at 400 DPI.
- Capitals are **never** touched: enlarging them instead made GOCR misread
  neighboring cells (`Z->2`, `V->N`, `W->_`) once the glyphs clipped toward
  the adjacent column.
- `0` is narrowed (not heightened) against round `O`. `8`/`9` are shrunk 6%
  to break their eszett/`g` ligature matches. `j` widens so its dotted
  ascender can't fold onto `J`.
- Every advance width stays at 600/1000 em, so the printed grid is
  pixel-identical to FreeMono's — this is a metric-compatible substitution.

## Build

Requires [FontForge](https://fontforge.org/) and the upstream `FreeMono.ttf`
(validated against GNU FreeFont `20211204+svn4273`, e.g. Debian/Ubuntu
package `fonts-freefont-ttf`):

    python3 scripts/make_ocrmono.py --out fonts/OcrMono.ttf

The built `.ttf` is not committed to git — every push to `main` builds it
fresh and attaches it to a [GitHub Release](../../releases) tagged with the
commit's short SHA, so you can grab a ready-to-use binary without running
FontForge yourself.

## Test

    pip install reportlab pytest
    sudo apt install gocr poppler-utils imagemagick
    pytest tests/                          # small CI-sized regression run

    # full-scale validation (144 pages, ~1M characters, several hours)
    python3 tests/run_gocr_batch.py 144 9

## License

GNU GPL v3+ with the GPL Font Exception, same as upstream GNU FreeFont — see
[LICENSE](LICENSE). You can freely embed this font in a document (print it,
publish it, scan it back) without that document being covered by the GPL.
Redistributing the font software itself must comply with the GPL.

GNU FreeFont is Copyright (C) 2002-2012 GNU Freefont contributors.
Modifications Copyright (C) 2026 Martin Monperrus.
