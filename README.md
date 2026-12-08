# CineScope — PT10: Phân tích hành vi xem phim và gợi ý bằng luật kết hợp

Dự án MovieLens 1M tại `F:\tqhdl`. **Phạm vi hiện tại: chỉ làm demo.** Dashboard và dữ liệu thực nghiệm đã sẵn sàng. Các tài liệu báo cáo đã có được giữ để tham khảo; không cần điền bìa hoặc thông tin nhóm để dùng demo. Xem kịch bản thao tác tại `demo/README.md`.

## Chạy dashboard

Nhấp đúp **`run_demo.cmd`**. Nếu dashboard đã chạy, trình duyệt sẽ mở lại phiên hiện có. Hoặc chạy bằng PowerShell:

```powershell
Set-Location 'F:\tqhdl'
.\.venv\Scripts\python.exe -m streamlit run app\dashboard.py
```

Mở http://127.0.0.1:8501. Dashboard dùng artifacts đã tính, không huấn luyện khi mở; có bộ lọc nhóm tuổi/cụm/thể loại, hai chế độ gợi ý, luật giải thích và tab kiểm chứng. Nếu chưa có artifacts, chạy pipeline bên dưới trước.

## Kết quả đã ghi nhận

| Nội dung | Kết quả |
|---|---|
| Dữ liệu gốc | 1.000.209 đánh giá; 6.040 người dùng; 3.883 phim trong danh mục |
| Chia thời gian | Train 700.148; validation 150.029; test 150.032; không chia nhóm timestamp |
| Apriori | 4.012 luật; support 0,08; confidence 0,60; lift ≥1,05; tập mục/số đếm khớp thư viện |
| Phân lớp chọn bằng CV | Logistic; test ROC-AUC 0,7306; F1 0,7478; threshold 0,35 từ validation |
| Phân cụm | K-means k=2; silhouette 0,1550; 4.807 người dùng đủ 5 phim thích |
| Đồ thị | 109 phim, 363 cạnh có hướng từ luật đơn |
| Gợi ý test | Recall@10 luật 0,05143; phổ biến 0,05187 — **chưa vượt baseline** |
| Tài liệu | PDF 27 trang nội dung / 36 trang tổng; DOCX; 13 slide; 18 biểu đồ chính và ảnh demo |

Số liệu chi tiết: `reports/final_evaluation.json`, `reports/tables/`. Test đã được đọc để đánh giá, không dùng để tiếp tục chỉnh cấu hình. Không suy ra quan hệ nhân quả hoặc tác động kinh doanh từ các kết quả offline.

## Tạo môi trường

Python đã kiểm chứng: 3.12.10; thư viện chốt trong `requirements.txt`. Có thể dùng Python 3.12 khác tương thích, nhưng cần chạy kiểm tra khi thay môi trường.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\check_environment.py
```

Trên máy hiện tại, bản Python do uv tải bị Application Control chặn; môi trường dùng bộ cài có chữ ký Python Software Foundation. Không cần tắt chính sách Windows. Có thể dùng uv để cài vào môi trường có sẵn: `uv pip install --python .venv\Scripts\python.exe -r requirements.txt`.

## Chạy lại dữ liệu và mô hình

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\run_eda.py
.\.venv\Scripts\python.exe scripts\run_pipeline.py
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\verify_delivery.py
```

Chạy từng phần bằng `--stage prepare`, `classify`, `rules`, `cluster`, `evaluate`.

- `prepare`: kiểm tra nguồn, ghép bảng không nhân dòng, chia thời gian, chuẩn hóa mô tả, thí nghiệm thiếu mô phỏng riêng, ma trận thưa và SVD.
- `classify`: 3-fold thời gian; fit tiền xử lý từng fold; Bernoulli NB viết từ đầu và logistic; chọn tham số trên train, ngưỡng trên validation.
- `rules`: Apriori viết từ đầu, đối chiếu mlxtend, khảo sát ngưỡng và Recall@10 validation; xếp hạng có giải thích, fallback phổ biến.
- `cluster`: K-means/phân cấp, elbow/silhouette, chân dung cụm; đồ thị luật và PageRank.
- `evaluate`: khóa lựa chọn rồi đánh giá test. Nếu cấu hình chốt không đổi, dùng bản đánh giá đã lưu. Nếu đã xem test rồi thay quyết định, phải lưu thí nghiệm và công khai giao thức mới; script không âm thầm ghi đè đánh giá.

Đặc trưng lịch sử train chỉ dùng thời điểm **nhỏ hơn** timestamp hiện tại; hàng cùng timestamp không nhìn thấy nhau. Validation/test dùng thống kê train đóng băng. Không gán nhãn âm cho cặp chưa đánh giá. Toàn bộ dữ liệu chỉ được dùng trong các biểu đồ EDA được gắn nhãn mô tả.

## Demo thay tham số

```powershell
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage rules --support 0.1
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage cluster --clusters 3
```

Đầu ra demo được ghi riêng với tiền tố `demo_`; không thay bộ chọn chính hoặc test. Xem `demo/README.md` cho kịch bản 5 phút và câu hỏi vấn đáp.

## Tạo tài liệu và ảnh demo

Node.js 20+ và Microsoft Edge. DOCX/PPTX được tạo bằng PaperJSX từ JSON; PDF dùng Edge từ cùng nội dung HTML để hỗ trợ tiếng Việt. Không cần license PaperJSX Pro. PowerPoint chỉ cần cho bước xuất ảnh xem trước slide tùy chọn.

```powershell
npm.cmd ci --ignore-scripts
# Khởi động dashboard trước khi chụp.
npm.cmd run screenshots
.\.venv\Scripts\python.exe scripts\build_publication.py
npm.cmd run documents
node scripts\export_report_pdf.mjs
.\.venv\Scripts\python.exe scripts\finalize_docx.py
.\.venv\Scripts\python.exe scripts\inspect_publication.py
.\.venv\Scripts\python.exe scripts\package_submission.py
```

Trên máy không có Edge, cần cài một Chromium được Playwright hỗ trợ và điều chỉnh `channel` trong hai script trình duyệt. Không bỏ qua kiểm tra TLS. DOCX có mục lục/danh mục dạng field và kết quả cache; số trang cache theo PDF chuẩn. Word có thể phân trang khác do phiên bản và thiết lập máy in; cần kiểm tra khi chỉnh bản Word.

`project_info.json` giữ tên lớp, nhóm, thành viên và ngày thi. Khi chưa điền, gói bàn giao mang tên `PT10_DRAFT_review_bundle.zip`; script không tạo tên/MSSV/chữ ký giả.

## Tệp chính

| Đường dẫn | Nội dung |
|---|---|
| `data/raw/` | Tệp gốc và manifest; không đưa vào Git, trừ hướng dẫn tải |
| `data/processed/` | Bảng tích hợp, chia tập, chuẩn hóa, ma trận thưa |
| `artifacts/` | Mô hình, bộ luật, cụm, mạng, lịch sử train và khóa đánh giá; không đưa vào Git |
| `reports/report.pdf`, `report.docx`, `slides.pptx` | Bộ tài liệu tham khảo |
| `reports/project_report.spec.json`, `slides.spec.json` | Nội dung JSON nguồn |
| `reports/tables/`, `reports/figures/` | Bảng số liệu và biểu đồ có thể kiểm tra |
| `notebooks/01_data_understanding.ipynb` | Khám phá dữ liệu |
| `notebooks/02_pipeline_demo.ipynb` | Kiểm tra kết quả và demo thực nghiệm |
| `demo/` | Ảnh thật, kịch bản và metadata trình duyệt |
| `deliverables/` | ZIP xem xét cục bộ; không đưa vào Git |

## Nguồn, giấy phép và tác giả

MovieLens 1M: https://grouplens.org/datasets/movielens/1m/. Trích dẫn Harper & Konstan (2015), https://doi.org/10.1145/2827872. Đọc README gốc; không mặc định dữ liệu là CC0/MIT và không phân phối lại dữ liệu gốc khi chưa có phép. Script dùng SHA-256 đã chốt từ danh mục TensorFlow Datasets; nếu cần dùng bản sao GitHub cố định theo commit, manifest ghi rõ URL thực tế.

Mục 3.5 của hướng dẫn học phần không cho AI sinh toàn bộ phần tự lập trình hoặc diễn giải. Dự án này là bản tham khảo có hỗ trợ AI; việc thuật toán không gọi thư viện ở phần lõi không chứng minh sinh viên tự viết. Nhóm cần tự thực hiện/kiểm chứng, hoàn thiện diễn giải và xác nhận cách sử dụng với giảng viên trước khi nộp. Không gán tác giả hoặc đóng góp giả.
