"""Inspect actual PDF pagination, Unicode text and native Office package structure."""
from pathlib import Path
import sys
import json
import re
import zipfile
from xml.etree import ElementTree as ET
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
spec = json.loads((ROOT / 'reports/project_report.spec.json').read_text(encoding='utf-8'))
reader = PdfReader(ROOT / 'reports/report.pdf')
normalize = lambda text: re.sub(r'\s+', ' ', text).strip()
page_map = {}
for number, page in enumerate(reader.pages, 1):
    text = normalize(page.extract_text() or '')
    for entry in spec['pages']:
        if text.startswith(normalize(entry['title'])):
            page_map[entry['title']] = number
if '--map-only' in sys.argv:
    print(json.dumps({'pages': len(reader.pages), 'page_map': page_map}, ensure_ascii=True))
    raise SystemExit(0)
missing = [entry['title'] for entry in spec['pages'] if entry['title'] not in page_map]
if missing:
    raise ValueError(f'Expected page headings not found in PDF: {missing}')
body = [entry for entry in spec['pages'] if entry['kind'] == 'body']
references = next(entry for entry in spec['pages'] if entry['kind'] == 'references')
start = page_map[body[0]['title']]
end = page_map[references['title']]
body_pages = end - start
assert 25 <= body_pages <= 35, f'Content must have 25–35 pages; found {body_pages}'
all_text = '\n'.join(page.extract_text() or '' for page in reader.pages)
assert 'Chương 1' in all_text and 'Chương 8' in all_text
assert not any(marker in all_text for marker in ['__TOC__', '__FIGURE_LIST__', '__TABLE_LIST__'])
with zipfile.ZipFile(ROOT / 'reports/slides.pptx') as archive:
    assert archive.testzip() is None
    slide_count = len([name for name in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', name)])
    assert slide_count <= 15
with zipfile.ZipFile(ROOT / 'reports/report.docx') as archive:
    assert archive.testzip() is None
    document = ET.fromstring(archive.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    texts = ''.join(document.itertext())
    assert 'Chương 8' in texts
    inline_images = len(document.findall('.//w:drawing', ns))
metadata = {'total_pages': len(reader.pages), 'content_pages': body_pages, 'content_start_page': start,
            'references_start_page': end, 'slides': slide_count, 'images_in_docx': inline_images,
            'vietnamese_text_verified': True, 'all_report_sections_found': True, 'page_map': page_map,
            'pdf_renderer': 'Microsoft Edge print-to-PDF from report JSON/HTML; PaperJSX DOCX/PPTX',
            'status': 'AI-assisted technical reference; member details and course compliance need human verification'}
(ROOT / 'reports/document_validation.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
chapters, content_rows, figure_rows, table_rows = set(), [], [], []
for entry in spec['pages']:
    page_number = page_map[entry['title']]
    if entry['kind'] == 'body' and entry['chapter'] not in chapters:
        chapters.add(entry['chapter']); content_rows.append((entry['title'], page_number))
    if entry['kind'] in ['references', 'appendix']:
        content_rows.append((entry['title'], page_number))
    figure_rows.extend((image['caption'], page_number) for image in entry['images'])
    if entry.get('table'):
        table_rows.append((entry['table']['caption'], page_number))
markdown_path = ROOT / 'reports/report.md'
markdown = markdown_path.read_text(encoding='utf-8')
for marker, values in [('__TOC__', content_rows), ('__FIGURE_LIST__', figure_rows), ('__TABLE_LIST__', table_rows)]:
    markdown = markdown.replace(marker, '\n'.join(f'- {title} — trang {number}' for title, number in values))
markdown_path.write_text(markdown.rstrip() + '\n', encoding='utf-8')
print(json.dumps({key: value for key, value in metadata.items() if key != 'page_map'}, ensure_ascii=False, indent=2))
