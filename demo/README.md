# Demo PT10

Phạm vi hiện tại chỉ gồm demo. Nhấp đúp `F:\tqhdl\run_demo.cmd` để mở; hoặc chạy từ `F:\tqhdl`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app\dashboard.py
```

Mở http://127.0.0.1:8501. Nếu chưa có artifacts, chạy `scripts/download_data.py` và `scripts/run_pipeline.py` trước.

## Kịch bản 5 phút

| Thời gian | Thao tác | Điểm cần nói |
|---|---|---|
| 0:00–0:40 | Mở tổng quan | KPI dùng lịch sử train; bộ lọc nhóm khác lựa chọn người dùng |
| 0:40–1:30 | Chọn tuổi 18–24, thể loại Comedy | Chỉ số và danh sách phim thay đổi theo đúng phạm vi |
| 1:30–3:00 | Chọn người dùng/phim thích, mở “Vì sao có gợi ý này?” | Nêu luật, support/confidence/lift/Kulczynski/IR; không gợi ý lại phim đã đánh giá |
| 3:00–4:00 | Xem cụm, mạng phim, tab kiểm chứng | Giải thích silhouette thấp vừa phải và Recall@10 luật chưa vượt baseline |
| 4:00–5:00 | Chạy đoạn mã theo câu hỏi | Đổi support hoặc số cụm, dùng đầu ra demo riêng |

```powershell
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage rules --support 0.1
.\.venv\Scripts\python.exe scripts\run_pipeline.py --stage cluster --clusters 3
```

Hai lệnh ghi đầu ra có tiền tố demo, không ghi đè bộ luật/cụm đã chốt hoặc đánh giá test. Không dùng demo thay cho số liệu chính thức trong báo cáo.

## Bằng chứng giao diện

- `01_dashboard_overview.png`: màn hình tổng quan thực tế.
- `02_dashboard_filtered.png`: sau lọc tuổi và thể loại.
- `03_dashboard_evidence.png`: tab kết quả kiểm chứng.
- `capture_metadata.json`: trình duyệt, độ phân giải, lỗi JavaScript.

PDF cho phép ảnh chụp **hoặc** video ≤3 phút. Bộ hiện tại dùng ảnh chụp; không tuyên bố đã quay video hay đã diễn tập với thành viên.

## Vấn đáp cần chuẩn bị

1. Giải thích một giao dịch, support và mẫu số khi có giỏ rỗng.
2. Vì sao confidence cao chưa đủ? Lift, Kulczynski và IR bổ sung gì?
3. Chỉ ra cách loại hàng hiện tại và timestamp bằng nhau khỏi lịch sử train.
4. Giải thích smoothing và phép chuẩn hóa xác suất của Bernoulli NB.
5. Vì sao baseline lớp phổ biến có F1 cao nhưng AUC 0,5?
6. Vì sao luật chưa vượt baseline gợi ý? Điều gì chưa thể kết luận từ test hiện tại?
7. Phân cụm dùng không gian nào? PCA chỉ có vai trò gì?
8. Phim trung tâm khác phim phổ biến hoặc phim chất lượng cao như thế nào?

Nhóm tự thực hành trả lời, xác nhận phần tự lập trình và diễn giải theo quy định AI của học phần.
