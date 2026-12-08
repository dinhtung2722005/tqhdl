from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / 'notebooks/02_pipeline_demo.ipynb'
if target.exists():
    raise SystemExit('Preserving existing completion notebook edits.')
notebook = nbf.v4.new_notebook()
notebook.metadata.kernelspec = {'display_name': 'Python (tqhdl .venv)', 'language': 'python', 'name': 'python3'}
notebook.cells = [
    nbf.v4.new_markdown_cell('# PT10 — Kiểm chứng pipeline và demo\n\nKết quả được đọc từ artifacts đã chốt. Chạy pipeline trước; không dùng notebook để chỉnh mô hình bằng test. Mã và bản nháp có hỗ trợ AI, xem `reports/AI_USAGE.md`.'),
    nbf.v4.new_code_cell("from pathlib import Path\nimport sys, json, subprocess\nimport pandas as pd\nfrom IPython.display import display, Image\ncurrent = Path.cwd().resolve()\nROOT = next(p for p in [current, *current.parents] if (p / 'config.yaml').is_file())\nsys.path.insert(0, str(ROOT))\nprint(ROOT)"),
    nbf.v4.new_code_cell("display(pd.read_csv(ROOT / 'reports/tables/split_summary.csv'))\ndisplay(pd.read_csv(ROOT / 'reports/tables/classification_cv_summary.csv'))\ndisplay(pd.read_csv(ROOT / 'reports/tables/classification_validation.csv'))"),
    nbf.v4.new_markdown_cell('## Test cuối — chỉ đọc, không chọn lại tham số\nBaseline và luật dùng cùng ứng viên và mẫu số; điểm chưa đánh giá vẫn là chưa biết.'),
    nbf.v4.new_code_cell("display(pd.read_csv(ROOT / 'reports/tables/classification_test.csv'))\ndisplay(pd.read_csv(ROOT / 'reports/tables/recommendation_test.csv'))\ndisplay(pd.read_csv(ROOT / 'reports/tables/success_criteria.csv'))"),
    nbf.v4.new_code_cell("display(pd.read_csv(ROOT / 'reports/tables/association_rules.csv').head())\ndisplay(pd.read_csv(ROOT / 'reports/tables/cluster_portraits.csv'))\ndisplay(pd.read_csv(ROOT / 'reports/tables/movie_centrality.csv').head())"),
    nbf.v4.new_markdown_cell('## Đổi support — đầu ra demo riêng\nLệnh sau chỉ dùng train/validation, không ghi đè bộ luật chốt hoặc test.'),
    nbf.v4.new_code_cell("result = subprocess.run([sys.executable, str(ROOT / 'scripts/run_pipeline.py'), '--stage', 'rules', '--support', '0.1'], cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8')\nprint(result.stdout)"),
    nbf.v4.new_markdown_cell('## Đổi số cụm — chạy khi được yêu cầu\nBỏ dấu chú thích để chạy; kết quả demo không thay cụm chính.'),
    nbf.v4.new_code_cell("# subprocess.run([sys.executable, str(ROOT / 'scripts/run_pipeline.py'), '--stage', 'cluster', '--clusters', '3'], cwd=ROOT, check=True)\ndisplay(Image(filename=str(ROOT / 'reports/figures/17_recommendation_comparison.png')))"),
    nbf.v4.new_markdown_cell('## Nhóm tự thực hành\nGiải thích ranh giới lịch sử, Apriori, smoothing NB, lựa chọn cụm và kết quả gợi ý chưa vượt baseline. Không thay tiêu chí hoặc ngưỡng bằng test hiện tại.')
]
nbf.validate(notebook)
nbf.write(notebook, target)
print(target)
