"""Package source, reproducible scripts, local runtime artifacts and report for review."""
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
info = json.loads((ROOT / 'project_info.json').read_text(encoding='utf-8'))
required = ['reports/report.docx', 'reports/report.pdf', 'reports/slides.pptx', 'reports/document_validation.json', 'demo/01_dashboard_overview.png', 'artifacts/evaluation.json']
for name in required:
    if not (ROOT / name).is_file() or not (ROOT / name).stat().st_size:
        raise FileNotFoundError(f'Required deliverable missing: {name}')
if info.get('class') and info.get('group'):
    import re
    label = re.sub(r'[^\w-]', '_', str(info['class']))
    group = re.sub(r'[^\w-]', '_', str(info['group']))
    filename = f'BCCD_004759_{label}_Nhom{group}_PT10.zip'
else:
    filename = 'PT10_DRAFT_review_bundle.zip'
output = ROOT / 'deliverables' / filename
output.parent.mkdir(exist_ok=True)
roots = ['src', 'scripts', 'app', 'tests', 'notebooks', 'reports', 'demo', 'artifacts', 'data/processed', '.streamlit', '.vscode']
top_files = ['README.md', 'PLAN.md', 'requirements.txt', 'requirements.in', 'pyproject.toml', 'config.yaml', 'project_info.json', 'package.json', 'package-lock.json', '.python-version', '.gitignore', '.gitattributes', 'data/raw/README.md']
files = set()
for directory in roots:
    for file in (ROOT / directory).rglob('*'):
        if not file.is_file() or '__pycache__' in file.parts or file.suffix in ['.pyc', '.log'] or file.name.endswith('.input.json') or file.name.startswith('demo_'):
            continue
        files.add(file)
for name in top_files:
    if (ROOT / name).is_file():
        files.add(ROOT / name)
with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for file in sorted(files):
        archive.write(file, file.relative_to(ROOT).as_posix())
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
    assert not any(name.startswith(('data/raw/ml-1m/', '.venv/', 'node_modules/')) for name in archive.namelist())
print(f'{output} ({output.stat().st_size:,} bytes; {len(files)} files)')
print('Local review bundle includes derived data/runtime history. Do not publish it as a public dataset; preserve GroupLens source/license conditions.')
