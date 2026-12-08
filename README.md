# CineScope — Demo gợi ý phim MovieLens

Demo **PT10: Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp**, xây dựng bằng Python và Streamlit trên MovieLens 1M.

Ứng dụng cho phép khám phá nhóm khán giả, chọn phim yêu thích và nhận gợi ý có giải thích bằng luật kết hợp. Dự án có **demo chạy trên máy cá nhân** và báo cáo phân tích kết quả thực nghiệm.

![Giao diện tổng quan CineScope](demo/01_dashboard_overview.png)

## Tính năng

- **Tổng quan dữ liệu:** 5 KPI về người dùng, phim, lượt đánh giá, tỷ lệ đánh giá tích cực và số luật.
- **Lọc khán giả:** theo nhóm tuổi, cụm sở thích và thể loại phim.
- **Gợi ý Top-K:** chọn người dùng có sẵn hoặc tự chọn các phim yêu thích.
- **Giải thích gợi ý:** xem phim đầu vào, luật áp dụng và các độ đo support, confidence, lift, Kulczynski, IR.
- **Xử lý lịch sử:** loại phim đã đánh giá ở chế độ người dùng; dùng phim phổ biến khi không có luật phù hợp.
- **Khám phá quan hệ:** heatmap sở thích các cụm và mạng phim liên quan.
- **Kiểm chứng mô hình:** xem kết quả phân lớp, phân cụm và so sánh gợi ý với phương pháp phổ biến.

## Mở demo trên máy đã cài đặt

Tại thư mục dự án, nhấp đúp **[`run_demo.cmd`](run_demo.cmd)**. Nếu dashboard đang chạy, launcher mở lại trang hiện có.

Hoặc chạy trong PowerShell:

```powershell
Set-Location 'F:\tqhdl'
.\.venv\Scripts\python.exe -m streamlit run app\dashboard.py
```

Truy cập **http://127.0.0.1:8501**. Dashboard nạp dữ liệu và mô hình đã tính sẵn, không huấn luyện lại khi mở.

## Cài đặt từ GitHub

### 1. Clone và tạo môi trường

Cần Git và Python 3.12. Môi trường đã kiểm chứng dùng **Python 3.12.10**. Các lệnh dưới đây dành cho Windows PowerShell; chạy từ thư mục bạn muốn lưu dự án.

```powershell
git clone https://github.com/dinhtung2722005/tqhdl.git
Set-Location tqhdl
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\check_environment.py
```

Nếu máy không có lệnh `py`, dùng `python -m venv .venv` với Python 3.12. Các lệnh gọi trực tiếp Python trong `.venv`, không cần kích hoạt môi trường bằng `Activate.ps1`.

### 2. Tải dữ liệu và tạo mô hình

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\run_pipeline.py
```

**Cần thực hiện bước này khi clone mới.** Dữ liệu gốc, dữ liệu đã xử lý, mô hình và bộ luật không được đưa vào Git. Script tải dữ liệu kiểm tra SHA-256 và ghi nguồn tải thực tế vào `data/raw/source_manifest.json`.

Pipeline lần lượt chạy: chuẩn bị dữ liệu → phân lớp → khai phá luật → phân cụm và đồ thị → đánh giá. Lần chạy đầu cần tính toán; thời gian phụ thuộc cấu hình máy. Chờ pipeline hoàn tất trước khi mở dashboard.

### 3. Chạy ứng dụng

```powershell
.\run_demo.cmd
```

Có thể dùng lệnh Streamlit ở phần trên. Khi chạy trực tiếp trong terminal, nhấn `Ctrl+C` để dừng máy chủ.

## Cách thử demo

1. Mở trang tổng quan và quan sát các KPI.
2. Lọc nhóm tuổi **18–24** và thể loại **Comedy** để xem phạm vi dữ liệu thay đổi.
3. Chọn **Theo người dùng**, chọn một người dùng và thay số phim gợi ý.
4. Mở **Vì sao có gợi ý này?** để xem luật và các độ đo.
5. Chuyển sang **Chọn phim yêu thích**, chọn các phim đầu vào và xem danh sách gợi ý mới.
6. Xem heatmap, mạng phim và tab **Kết quả kiểm chứng**.

Bộ lọc nhóm xác định phạm vi thống kê; danh sách gợi ý dành cho người dùng hoặc tập phim đang chọn. KPI số luật ghi rõ phạm vi toàn mô hình.

Kịch bản 5 phút và các ảnh thao tác: **[demo/README.md](demo/README.md)**.

## Báo cáo

Bản báo cáo cập nhật từ kết quả thực nghiệm của dự án, gồm 8 chương theo CRISP-DM, hình/bảng, tài liệu tham khảo và phụ lục:

- [Báo cáo PDF](reports/report.pdf)
- [Báo cáo Word](reports/report.docx)
- [Nội dung có thể xem trên GitHub](reports/report.md)

Thông tin lớp, nhóm và thành viên chưa được cung cấp nên giữ trống. Bản báo cáo khai báo hỗ trợ AI tại phụ lục; các kết quả chưa vượt baseline được trình bày đầy đủ.

## Công nghệ và phương pháp

| Thành phần | Công nghệ / phương pháp |
|---|---|
| Giao diện | Streamlit, Plotly |
| Xử lý dữ liệu | pandas, NumPy, SciPy, PyArrow |
| Luật kết hợp | Apriori triển khai trong source, đối chiếu với mlxtend |
| Phân lớp | Bernoulli Naïve Bayes triển khai trong source; Logistic Regression và baseline bằng scikit-learn |
| Phân cụm | K-means, phân cụm phân cấp Ward |
| Giảm chiều | Truncated SVD trên ma trận thưa |
| Đồ thị | NetworkX, PageRank |
| Kiểm tra | pytest, Streamlit AppTest |

Điểm từ **4 sao** được xem là thích; các cặp chưa đánh giá giữ trạng thái chưa biết. Dữ liệu được chia theo thời gian, giữ nguyên nhóm có cùng timestamp. Đặc trưng lịch sử train chỉ dùng đánh giá trước thời điểm của hàng hiện tại; validation/test dùng thống kê train đóng băng.

## Kết quả thực nghiệm hiện có

| Nội dung | Kết quả |
|---|---|
| MovieLens 1M | 1.000.209 đánh giá, 6.040 người dùng, 3.883 phim trong danh mục |
| Train / validation / test | 700.148 / 150.029 / 150.032 đánh giá |
| Bộ luật được chọn | 4.012 luật; support ≥ 0,08; confidence ≥ 0,60; lift ≥ 1,05 |
| Logistic Regression — test | ROC-AUC 0,7306; F1 0,7478 |
| Phân cụm được chọn | K-means, 2 cụm; silhouette 0,1550 |
| Mạng phim | 109 nút, 363 cạnh có hướng |
| Recall@10 — gợi ý bằng luật | 0,05143 |
| Recall@10 — gợi ý phim phổ biến | 0,05187 |

Gợi ý bằng luật **chưa vượt phương pháp phổ biến về Recall@10** trong lần đánh giá này. Các độ đo offline chỉ dựa trên đánh giá đã quan sát; đây không phải bằng chứng về tác động đến người xem thực tế.

Chi tiết: [kết quả phân lớp](reports/tables/classification_test.csv), [kết quả gợi ý](reports/tables/recommendation_test.csv), [đánh giá tổng hợp](reports/final_evaluation.json).

## Chạy từng bước và thử tham số

Chạy các bước theo thứ tự khi chưa có dữ liệu đầu ra:

```powershell
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage prepare
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage classify
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage rules
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage cluster
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage evaluate
```

Sau khi đã chạy pipeline, có thể thử tham số phục vụ demo:

```powershell
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage rules --support 0.1
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage cluster --clusters 3
```

Hai lệnh thử ghi đầu ra riêng với tiền tố `demo_`; dashboard tiếp tục dùng bộ kết quả đã chốt. Các lệnh này không thay mô hình chính hoặc ghi đè kết quả test. Cấu hình chính nằm trong [`config.yaml`](config.yaml).

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Bộ kiểm tra bao gồm hợp đồng dữ liệu, rò rỉ lịch sử, thuật toán Apriori và Naïve Bayes so với thư viện, điều kiện gợi ý và thao tác dashboard. Kiểm tra giao diện cần bộ dữ liệu/mô hình được tạo ở bước pipeline.

## Cấu trúc dự án

```text
tqhdl/
├── app/dashboard.py          # Giao diện Streamlit
├── src/
│   ├── data/                 # Tải, kiểm tra, tích hợp và chia dữ liệu
│   ├── features/             # Đặc trưng lịch sử
│   ├── association/          # Apriori, luật và các độ đo
│   ├── classification/       # Naïve Bayes, huấn luyện và so sánh
│   ├── clustering/           # Phân cụm, chân dung và đồ thị phim
│   ├── recommendation/       # Xếp hạng gợi ý và fallback
│   └── evaluation/           # Đánh giá cuối
├── scripts/                  # Các lệnh chạy pipeline và tiện ích
├── tests/                    # Kiểm tra thuật toán, dữ liệu và giao diện
├── data/raw/                 # Dữ liệu gốc tải về, không lưu trên Git
├── data/processed/           # Dữ liệu đã xử lý, không lưu trên Git
├── artifacts/                # Mô hình và bộ luật, không lưu trên Git
├── notebooks/                # Khám phá dữ liệu và thực nghiệm
├── demo/                     # Ảnh giao diện và kịch bản demo
├── reports/tables/           # Bảng kết quả thực nghiệm
├── reports/figures/          # Biểu đồ đã xuất
├── config.yaml               # Cấu hình dữ liệu và thuật toán
├── requirements.txt          # Phiên bản thư viện Python
└── run_demo.cmd              # Mở nhanh trên Windows
```

Dashboard và pipeline chính chỉ cần Python. Các script tạo tài liệu/chụp ảnh bằng Node.js trong repo là tiện ích tùy chọn, không cần để mở demo.

## Xử lý lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Thiếu `.venv` hoặc lỗi `ModuleNotFoundError` | Tạo môi trường và cài `requirements.txt`; dùng đúng Python trong `.venv` |
| Dashboard báo chưa có bộ kết quả | Chạy `scripts/download_data.py`, sau đó `scripts/run_pipeline.py` đến khi hoàn tất |
| Cổng 8501 đang được sử dụng | Dùng `run_demo.cmd` để mở phiên hiện có; hoặc chạy Streamlit với `--server.port=8502` |
| Tải dữ liệu lỗi kết nối/chứng chỉ | Kiểm tra mạng và chứng chỉ hệ thống rồi chạy lại; giữ kiểm tra TLS và SHA-256 |

## Nguồn dữ liệu và ghi nhận

- Nguồn: [MovieLens 1M — GroupLens](https://grouplens.org/datasets/movielens/1m/). Điều kiện sử dụng nằm trong `data/raw/ml-1m/README` sau khi tải.
- Tài liệu dữ liệu: F. Maxwell Harper và Joseph A. Konstan (2015), [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872).
- Dự án có hỗ trợ AI trong quá trình triển khai. Chi tiết tại [AI_USAGE.md](reports/AI_USAGE.md); việc thuật toán được triển khai trong source không đồng nghĩa xác nhận sinh viên tự viết toàn bộ.
