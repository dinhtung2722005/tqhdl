"""Rasterize selected actual PDF pages for visual review; does not change the PDF."""
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
output = ROOT / '.cache/pdf_preview'
output.mkdir(parents=True, exist_ok=True)
with pymupdf.open(ROOT / 'reports/report.pdf') as document:
    for page_number in [3, 6, 12, 20, 22, 29, 31, 35]:
        document[page_number - 1].get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4)).save(output / f'page_{page_number:02d}.png')
print(output)
