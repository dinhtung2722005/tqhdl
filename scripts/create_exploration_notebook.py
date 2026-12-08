"""Create a runnable exploration notebook without overwriting manual edits."""
from pathlib import Path
import sys
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
destination = ROOT / "notebooks/01_data_understanding.ipynb"
if destination.exists():
    raise SystemExit(f"Notebook already exists; preserving edits: {destination}")

notebook = nbf.v4.new_notebook()
notebook.metadata.kernelspec = {"display_name": "Python (tqhdl .venv)", "language": "python", "name": "python3"}
notebook.metadata.language_info = {"name": "python", "version": sys.version.split()[0]}
notebook.cells = [
    nbf.v4.new_markdown_cell("""# PT10 — Hiểu dữ liệu MovieLens 1M (bước 3)

Chọn Python từ `.venv` của dự án rồi **Run All**. Chạy `scripts/download_data.py` trước nếu chưa có dữ liệu.

Notebook mô tả **toàn bộ dữ liệu gốc**, không huấn luyện mô hình hay chia tập. Không dùng thống kê toàn bộ làm đặc trưng dự đoán trong các bước sau. Không sửa các tệp DAT gốc.
"""),
    nbf.v4.new_code_cell("""from pathlib import Path
import sys
import json
import pandas as pd
from IPython.display import display, Image

current = Path.cwd().resolve()
project_root = next((p for p in [current, *current.parents] if (p / 'config.yaml').is_file()), None)
if project_root is None:
    raise RuntimeError('Mở notebook từ thư mục dự án tqhdl.')
sys.path.insert(0, str(project_root))
from src.project import ROOT, load_config
from src.data.exploration import run_exploration
print('Project:', ROOT)
print('Python:', sys.executable)
"""),
    nbf.v4.new_markdown_cell("## Chạy lại khảo sát\nĐọc dữ liệu gốc, kiểm tra hash/khóa/thiếu/trùng và tạo lại bảng, biểu đồ, báo cáo. Không xóa hoặc điền dữ liệu."),
    nbf.v4.new_code_cell("""summary = run_exploration(load_config(), ROOT)
display(pd.DataFrame([(k, v) for k, v in summary.items() if k != 'source_sha256'], columns=['Chỉ số', 'Giá trị']))
"""),
    nbf.v4.new_markdown_cell("## Từ điển dữ liệu và chất lượng\nMã tuổi là nhóm tuổi; mã nghề và ID không phải đại lượng để tính trung bình. Mã vùng giữ dạng chuỗi."),
    nbf.v4.new_code_cell("""display(pd.read_csv(ROOT / 'reports/tables/data_dictionary.csv'))
display(pd.read_csv(ROOT / 'reports/tables/column_quality.csv'))
checks = pd.read_csv(ROOT / 'reports/tables/quality_checks.csv')
display(checks)
"""),
    nbf.v4.new_markdown_cell("## Thống kê mô tả\nPhim chưa có đánh giá vẫn nằm trong thống kê số lượt/phim với giá trị 0. Không tự gán các cặp chưa đánh giá thành không thích."),
    nbf.v4.new_code_cell("""display(pd.read_csv(ROOT / 'reports/tables/descriptive_statistics.csv'))
display(pd.read_csv(ROOT / 'reports/tables/rating_distribution.csv'))
display(pd.read_csv(ROOT / 'reports/tables/age_distribution.csv'))
"""),
    nbf.v4.new_markdown_cell("## Biểu đồ\nHeatmap dùng tỷ lệ đánh giá ≥4 theo thể loại–nhóm tuổi. Một phim có thể có nhiều thể loại; không cộng các nhóm để suy ra tổng đánh giá."),
    nbf.v4.new_code_cell("""figures = json.loads((ROOT / 'reports/figure_manifest.json').read_text(encoding='utf-8'))['figures']
for figure in figures:
    display(Image(filename=str(ROOT / 'reports/figures' / figure['filename'])))
    print(figure['caption'])
"""),
    nbf.v4.new_code_cell("""# Số mẫu phải được xem cùng tỷ lệ thích khi diễn giải heatmap.
genre_age = pd.read_csv(ROOT / 'reports/tables/genre_age_statistics.csv')
display(genre_age.pivot(index='genre', columns='age', values='rating_count'))
"""),
    nbf.v4.new_markdown_cell("""## Phần nhóm tự thảo luận

- Nhận xét mức lệch số đánh giá theo người dùng/phim và ảnh hưởng dự kiến đến support.
- Đối chiếu số mẫu của các ô heatmap trước khi diễn giải khác biệt.
- Giải thích cảnh báo mã vùng và vì sao chưa đủ căn cứ xóa dữ liệu.
- Ghi nhận tình trạng thiếu thực tế; xác nhận với giảng viên cách đáp ứng yêu cầu so sánh xử lý thiếu nếu không có thiếu.
- Chưa suy ra quan hệ nhân quả, chất lượng gợi ý hoặc hiệu quả phân lớp.

Nguồn: [GroupLens](https://grouplens.org/datasets/movielens/1m/). Xem `data/raw/source_manifest.json` để biết URL tải thực tế và checksum; xem `reports/AI_USAGE.md` về công cụ hỗ trợ.
"""),
]
nbf.validate(notebook)
destination.parent.mkdir(parents=True, exist_ok=True)
nbf.write(notebook, destination)
print(destination)
