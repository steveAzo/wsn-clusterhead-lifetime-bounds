"""PNG copies of the figures for the Word build: figs/*.pdf -> figs/*.png (300 dpi).
Usage (from Paper5/draft): python -I ../paper_tools/make_pngs.py .
"""
import pathlib
import sys

import pymupdf

d = pathlib.Path(sys.argv[1])
for pdf in sorted((d / "figs").glob("*.pdf")):
    with pymupdf.open(pdf) as doc:
        doc[0].get_pixmap(dpi=300).save(pdf.with_suffix(".png"))

print("figure PNGs written")
