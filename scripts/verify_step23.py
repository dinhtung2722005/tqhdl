"""Verify generated EDA artifacts agree with the source and each other."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nbformat
import pandas as pd
from src.data.acquisition import fetch_dataset
from src.project import ROOT, load_config

config = load_config()
manifest = fetch_dataset(config, ROOT)
summary = json.loads((ROOT / 'reports/eda_summary.json').read_text(encoding='utf-8'))
quality = json.loads((ROOT / 'reports/data_quality.json').read_text(encoding='utf-8'))
figures = json.loads((ROOT / 'reports/figure_manifest.json').read_text(encoding='utf-8'))['figures']

assert summary['ratings'] == config['dataset']['expected_rows']['ratings']
assert summary['users'] == config['dataset']['expected_rows']['users']
assert summary['catalog_movies'] == config['dataset']['expected_rows']['movies']
assert summary['rated_movies'] + summary['unrated_catalog_movies'] == summary['catalog_movies']
assert quality['blocking_issue_count'] == 0
assert quality['join_preserves_rating_rows']
assert quality['source_integrity']['verified_against_manifest']
assert not quality['source_integrity']['mismatched_files']
for name, value in summary['source_sha256'].items():
    assert value == manifest['sha256'][f'ml-1m/{name}']
distribution = pd.read_csv(ROOT / 'reports/tables/rating_distribution.csv')
assert distribution['count'].sum() == summary['ratings']
assert abs(distribution['percent'].sum() - 100) < 1e-9
movie_activity = pd.read_csv(ROOT / 'reports/tables/movie_activity.csv')
assert movie_activity['rating_count'].sum() == summary['ratings']
assert len(movie_activity) == summary['catalog_movies']
notebook = nbformat.read(ROOT / 'notebooks/01_data_understanding.ipynb', as_version=4)
nbformat.validate(notebook)
report_html = (ROOT / 'reports/eda_report.html').read_text(encoding='utf-8')
assert report_html.count('data:image/png;base64,') == len(figures) == 7
for figure in figures:
    path = ROOT / config['analysis']['figures_dir'] / figure['filename']
    assert path.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'), path
print(f"Verified source hashes, relationships, totals, notebook and {len(figures)} embedded plots.")
