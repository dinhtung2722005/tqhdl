# PT10 — Phân tích hành vi xem phim và gợi ý bằng luật kết hợp

Dự án tại `F:\tqhdl`. Xem `PLAN.md` để biết yêu cầu môn học và kế hoạch đầy đủ.

## Phạm vi đã triển khai

- Bước 2: môi trường Python, thư viện và khung thư mục.
- Bước 3: tải MovieLens 1M có kiểm tra SHA-256 bản gốc; khảo sát ba bảng; xuất báo cáo sức khỏe, từ điển dữ liệu, thống kê và biểu đồ.
- Chưa thực hiện làm sạch để huấn luyện, chia tập, SVD, luật kết hợp, phân lớp, phân cụm hoặc dashboard.
- Kết quả khám phá dùng toàn bộ dữ liệu và chỉ phục vụ mô tả. Không dùng trực tiếp thống kê này làm đặc trưng cho mô hình; các bước sau phải chia tập trước tiền xử lý có học.

## Chạy trên máy hiện tại

Mở PowerShell tại thư mục dự án. Gọi trực tiếp Python trong `.venv` để không cần thay đổi execution policy hoặc kích hoạt môi trường:

```powershell
Set-Location 'F:\tqhdl'
.\.venv\Scripts\python.exe scripts\check_environment.py
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\run_eda.py
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\verify_step23.py
```

Mở `reports\eda_report.html` để xem báo cáo cùng biểu đồ, hoặc notebook `notebooks\01_data_understanding.ipynb` trong VS Code, chọn interpreter `.venv`.

Nếu dữ liệu đã tải và có manifest, lần chạy sau chỉ kiểm tra tệp cục bộ. Dùng `--refresh` để đối chiếu và tải lại từ nguồn khi thực sự cần.

## Tạo lại môi trường trên máy khác

Cài Python 3.12 từ python.org hoặc một nguồn được máy cho phép. Trên máy hiện tại, bản phân phối do uv tự tải bị Windows Application Control chặn, nên đã dùng bộ cài Python Software Foundation có chữ ký hợp lệ. Không cần tắt chính sách bảo vệ.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\check_environment.py
```

`requirements.in` chứa các phụ thuộc trực tiếp được chọn để tương thích trên máy hiện tại; `requirements.txt` chốt toàn bộ môi trường đã kiểm chứng. Tệp `.python-version` ghi phiên bản đã chạy. Với uv đã có sẵn, có thể thay lệnh cài bằng `uv pip install --python .venv\Scripts\python.exe -r requirements.txt`.

Script tải dùng `truststore` để xác thực HTTPS bằng kho chứng chỉ hệ thống; không bỏ qua kiểm tra chứng chỉ.

## Đầu ra bước 3

| Đường dẫn | Nội dung |
|---|---|
| `data/raw/ml-1m/` | Ba bảng gốc và README của GroupLens |
| `data/raw/source_manifest.json` | URL thực tải, thời điểm UTC, SHA-256 đã chốt, hash từng tệp và MD5 tính cục bộ |
| `reports/environment.json` | Python, thư viện, kiểm tra imports |
| `reports/data_quality.json` | Kết quả kiểm tra có cấu trúc |
| `reports/eda_report.html` | Báo cáo khảo sát độc lập, nhúng biểu đồ để dễ mở/chia sẻ |
| `reports/eda_report.md` | Bản văn bản cùng số liệu và liên kết hình |
| `reports/tables/` | Từ điển dữ liệu, chất lượng cột, thống kê, phân bố và bảng nguồn cho hình |
| `reports/figures/` | Biểu đồ PNG dùng trong báo cáo |
| `notebooks/01_data_understanding.ipynb` | Notebook chạy lại khảo sát và xem số mẫu, bảng, hình |

Mọi số liệu báo cáo được tính lại từ tệp gốc; không chỉnh tay. Kết quả kiểm tra bất thường quan trọng khiến `run_eda.py` trả mã thoát 2 sau khi vẫn ghi báo cáo để xem xét. Những cảnh báo như mã vùng không theo mẫu ZIP Mỹ không tự động dẫn đến xóa dữ liệu.

## Nguồn và diễn giải

Dữ liệu đánh giá không phải nhật ký xem phim đầy đủ. Mã tuổi là nhóm tuổi; nghề nghiệp là mã định danh; một phim có thể thuộc nhiều thể loại. Tỷ lệ thích được tính từ các đánh giá quan sát được, không phải từ tất cả cặp người dùng–phim.

Các bảng thể loại có thể tính một phim ở nhiều nhóm; số đánh giá giữa các nhóm thể loại không được cộng để suy ra tổng lượt đánh giá. Những phần thảo luận học thuật và khuyến nghị cuối cùng cần nhóm tự diễn giải từ kết quả.

Xem `data/raw/README.md` về điều kiện sử dụng và trích dẫn; không đưa dữ liệu gốc vào kho công khai. Xem `reports/AI_USAGE.md` để ghi nhận phạm vi hỗ trợ công cụ theo mục 3.5 của tài liệu học phần.
