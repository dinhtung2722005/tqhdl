"""Verify the completed technical delivery without recomputing or retuning test scores."""
from pathlib import Path
import sys
import json
import zipfile
from xml.etree import ElementTree as ET
import pandas as pd
import nbformat
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.project import load_config
from src.data.acquisition import fetch_dataset
from src.recommendation.engine import RuleRecommender

config = load_config()
manifest = fetch_dataset(config, ROOT)
evaluation = json.loads((ROOT / 'artifacts/evaluation.json').read_text(encoding='utf-8'))
validation = json.loads((ROOT / 'reports/document_validation.json').read_text(encoding='utf-8'))
preparation = json.loads((ROOT / 'artifacts/preparation.json').read_text(encoding='utf-8'))
assert preparation['source_sha256'] == manifest['sha256']
assert sum(item['rows'] for item in preparation['splits']) == config['dataset']['expected_rows']['ratings']
assert preparation['splits'][0]['max_timestamp'] < preparation['splits'][1]['min_timestamp']
assert preparation['splits'][1]['max_timestamp'] < preparation['splits'][2]['min_timestamp']
nulls, processed_rows = {}, 0
for batch in pq.ParquetFile(ROOT / 'data/processed/ratings_integrated.parquet').iter_batches(batch_size=50000):
    processed_rows += batch.num_rows
    for column, values in zip(batch.schema.names, batch.columns):
        nulls[column] = nulls.get(column, 0) + values.null_count
assert processed_rows == config['dataset']['expected_rows']['ratings'] and sum(nulls.values()) == 0
pd.DataFrame([{'column': column, 'missing_after_processing': count, 'rows': processed_rows} for column, count in nulls.items()]).to_csv(ROOT / 'reports/tables/processed_data_quality.csv', index=False, encoding='utf-8-sig')
assert 25 <= validation['content_pages'] <= 35 and validation['slides'] <= 15
assert validation['vietnamese_text_verified'] and validation['all_report_sections_found']
rules = json.loads((ROOT / 'artifacts/rules.json').read_text(encoding='utf-8'))
assert rules['selection']['library_match'] and len(rules['rules']) == rules['selection']['rules'] >= 5
engine = RuleRecommender(rules['rules'], rules['popularity'], rules['catalog'])
histories = json.loads((ROOT / 'artifacts/histories.json').read_text(encoding='utf-8'))['users']
for user in histories[::max(1, len(histories) // 20)]:
    recs = engine.recommend(user['liked'], user['seen'], k=10)
    ids = [row['movie_id'] for row in recs]
    assert len(ids) == len(set(ids)) and not set(ids).intersection(user['seen'])
for path in (ROOT / 'notebooks').glob('*.ipynb'):
    nbformat.validate(nbformat.read(path, as_version=4))
with zipfile.ZipFile(ROOT / 'reports/report.docx') as archive:
    assert archive.testzip() is None
    document = ET.fromstring(archive.read('word/document.xml'))
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    instructions = [node.text or '' for node in document.findall('.//w:instrText', ns)]
    assert sum('TOC' in text for text in instructions) == 3
    text = ''.join(document.itertext())
    assert '__TOC__' not in text and '__FIGURE_LIST__' not in text
    for margin in document.findall('.//w:sectPr/w:pgMar', ns):
        assert margin.attrib[f"{{{ns['w']}}}left"] == '1701'
        assert margin.attrib[f"{{{ns['w']}}}right"] == '1134'
    sizes = document.findall('.//w:rPr/w:sz', ns)
    assert sizes and all(node.attrib[f"{{{ns['w']}}}val"] == '26' for node in sizes)
figures = sorted(path.name for path in (ROOT / 'reports/figures').glob('[0-9][0-9]_*.png'))
assert len(figures) >= 10
for name in ['01_dashboard_overview.png', '02_dashboard_filtered.png', '03_dashboard_evidence.png']:
    assert (ROOT / 'demo' / name).stat().st_size > 10000
report = {'technical_delivery_verified': True, 'main_figures': len(figures), 'pdf_content_pages': validation['content_pages'],
          'processed_rows_verified': processed_rows, 'processed_missing_cells': sum(nulls.values()),
          'slides': validation['slides'], 'test_fingerprint': evaluation['selection_fingerprint'],
          'unmet_quality_criteria': [row['criterion'] for row in evaluation['criteria'] if not row['passed']],
          'human_pending': ['Member/class/group details and actual contribution signatures', 'Course AI policy: student implementation and interpretation verification', 'Instructor review of controlled missingness experiment', 'Team rehearsal and actual submission schedule']}
(ROOT / 'reports/delivery_verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
