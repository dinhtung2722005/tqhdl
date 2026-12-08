"""Set academic OOXML formatting and cached, updateable TOC fields without Office automation."""
from pathlib import Path
import json
import zipfile
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'reports/report.docx'
spec = json.loads((ROOT / 'reports/project_report.spec.json').read_text(encoding='utf-8'))
page_map = json.loads((ROOT / 'reports/pdf_page_map.json').read_text(encoding='utf-8'))
with zipfile.ZipFile(path) as archive:
    entries = {name: archive.read(name) for name in archive.namelist()}
doc = minidom.parseString(entries['word/document.xml'])
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def node(name, attrs=None, text=None):
    result = doc.createElementNS(W, 'w:' + name)
    for key, value in (attrs or {}).items():
        result.setAttributeNS(W, 'w:' + key, str(value))
    if text is not None:
        result.appendChild(doc.createTextNode(str(text)))
    return result
def child(parent, name):
    result = next((item for item in parent.childNodes if item.nodeType == item.ELEMENT_NODE and item.tagName == 'w:' + name), None)
    if result is None:
        result = node(name); parent.insertBefore(result, parent.firstChild)
    return result
def text_of(paragraph):
    return ''.join(item.firstChild.data if item.firstChild else '' for item in paragraph.getElementsByTagName('w:t'))
def run(text):
    result = node('r'); result.appendChild(node('t', text=text)); return result
def field_run(kind, instruction=None):
    result = node('r')
    if instruction is None:
        result.appendChild(node('fldChar', {'fldCharType': kind}))
    else:
        element = node('instrText', text=instruction)
        element.setAttribute('xml:space', 'preserve'); result.appendChild(element)
    return result

chapters, contents, figures, tables = set(), [], [], []
for page in spec['pages']:
    if page['kind'] == 'body' and page['chapter'] not in chapters:
        chapters.add(page['chapter']); contents.append((page['title'], page_map[page['title']]))
    if page['kind'] in ['references', 'appendix']:
        contents.append((page['title'], page_map[page['title']]))
    for image in page['images']:
        figures.append((image['caption'], page_map[page['title']]))
    if page.get('table'):
        tables.append((page['table']['caption'], page_map[page['title']]))
field_specs = {
    '__TOC__': ('TOC \\o "1-1" \\h \\z', contents),
    '__FIGURE_LIST__': ('TOC \\h \\z \\t "PT10Figure,1"', figures),
    '__TABLE_LIST__': ('TOC \\h \\z \\t "PT10Table,1"', tables),
}
replaced = 0
front_titles = {page['title'] for page in spec['pages'] if page['kind'] in ['cover', 'front', 'toc', 'figure_list', 'table_list']}
for paragraph in list(doc.getElementsByTagName('w:p')):
    text = text_of(paragraph)
    properties = child(paragraph, 'pPr')
    spacing = child(properties, 'spacing'); spacing.setAttributeNS(W, 'w:line', '312'); spacing.setAttributeNS(W, 'w:lineRule', 'auto')
    if text in front_titles:
        child(properties, 'pStyle').setAttributeNS(W, 'w:val', 'Title')
    if text.startswith('Hình '):
        child(properties, 'pStyle').setAttributeNS(W, 'w:val', 'PT10Figure')
    elif text.startswith('Bảng '):
        child(properties, 'pStyle').setAttributeNS(W, 'w:val', 'PT10Table')
    if text not in field_specs:
        continue
    instruction, values = field_specs[text]
    original_section = next((item for item in properties.childNodes if item.nodeType == item.ELEMENT_NODE and item.tagName == 'w:sectPr'), None)
    for index, (label, number) in enumerate(values):
        entry = node('p')
        ppr = node('pPr'); ppr.appendChild(node('pStyle', {'val': 'TOC1'}))
        tabs = node('tabs'); tabs.appendChild(node('tab', {'val': 'right', 'leader': 'dot', 'pos': '9071'})); ppr.appendChild(tabs)
        entry.appendChild(ppr)
        if index == 0:
            entry.appendChild(field_run('begin')); entry.appendChild(field_run('', instruction)); entry.appendChild(field_run('separate'))
        entry.appendChild(run(label))
        tab_run = node('r'); tab_run.appendChild(node('tab')); entry.appendChild(tab_run)
        entry.appendChild(run(number))
        if index == len(values) - 1:
            entry.appendChild(field_run('end'))
            if original_section is not None:
                ppr.appendChild(original_section.cloneNode(deep=True))
        paragraph.parentNode.insertBefore(entry, paragraph)
    paragraph.parentNode.removeChild(paragraph)
    replaced += 1
if replaced != 3:
    raise ValueError('Expected a newly generated DOCX with three TOC placeholders; rerender DOCX before finalization.')
for section in doc.getElementsByTagName('w:sectPr'):
    margin = child(section, 'pgMar')
    for key, value in {'top': 1134, 'bottom': 1134, 'left': 1701, 'right': 1134, 'footer': 567, 'header': 567}.items():
        margin.setAttributeNS(W, 'w:' + key, str(value))
    size = child(section, 'pgSz'); size.setAttributeNS(W, 'w:w', '11906'); size.setAttributeNS(W, 'w:h', '16838')
for item in doc.getElementsByTagName('w:r'):
    props = child(item, 'rPr')
    fonts = child(props, 'rFonts')
    for name in ['ascii', 'hAnsi', 'eastAsia', 'cs']:
        fonts.setAttributeNS(W, 'w:' + name, 'Times New Roman')
    child(props, 'sz').setAttributeNS(W, 'w:val', '26')
    child(props, 'szCs').setAttributeNS(W, 'w:val', '26')
entries['word/document.xml'] = doc.toxml(encoding='UTF-8')
styles = minidom.parseString(entries['word/styles.xml'])
for style_id in ['PT10Figure', 'PT10Table', 'TOC1', 'Title']:
    if not any(item.getAttribute('w:styleId') == style_id for item in styles.getElementsByTagName('w:style')):
        style = styles.createElementNS(W, 'w:style'); style.setAttribute('w:type', 'paragraph'); style.setAttribute('w:styleId', style_id)
        name = styles.createElementNS(W, 'w:name'); name.setAttribute('w:val', style_id); style.appendChild(name)
        styles.documentElement.appendChild(style)
entries['word/styles.xml'] = styles.toxml(encoding='UTF-8')
temporary = path.with_name('report.finalizing.docx')
with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED) as archive:
    for name, data in entries.items():
        archive.writestr(name, data)
temporary.replace(path)
print('DOCX finalized: Times New Roman 13, 1.3 spacing, A4 margins, three cached updateable TOC fields.')
