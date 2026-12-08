# Kế hoạch dự án PT10 — Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp

- Phạm vi hiện tại: **demo và báo cáo**, cập nhật theo yêu cầu viết báo cáo mới nhất. Thông tin lớp, nhóm và thành viên giữ trống khi chưa được cung cấp.
- Trạng thái demo: dashboard, pipeline và dữ liệu đã sẵn sàng; mở bằng `run_demo.cmd` tại thư mục dự án.
- Báo cáo dùng kết quả thực nghiệm đã chốt; bổ sung nguyên lý mô hình, cách xếp hạng, diễn giải luật và phân tích lỗi. Thông tin phân công thực tế do nhóm hoàn thiện.
- Thư mục dự án: `F:\tqhdl`.
- Tài liệu căn cứ: `C:\Users\Dinh Tung 2255\Downloads\BaoCaoChuyenDe_004759_PhanTichTrucQuanHoaDuLieu.pdf`.
- Phạm vi đối chiếu: mục 3 (trang 3–5), PT10 (trang 11), mục 5 (trang 12–13), mục 6–8 (trang 13–16).
- Quy ước: **Bắt buộc** là yêu cầu trong PDF; **Đề xuất** là quyết định triển khai của dự án; **Mở rộng** là phần làm sau khi đạt yêu cầu chính.
- Tiến độ dùng tuần tương đối vì chưa có ngày thi và hạn nộp cụ thể. PDF quy định nộp bản chính thức chậm nhất 7 ngày trước buổi thi.

## Tiến độ cập nhật ngày 08/12/2026

| Bước | Trạng thái | Kết quả |
|---|---|---|
| 2. Môi trường và khung dự án | Hoàn thành | Python 3.12.10, `.venv`, thư viện, requirements đã chốt, cấu hình, README, khung thư mục |
| 3. Tải và khảo sát MovieLens 1M | Hoàn thành | Dữ liệu có SHA-256 khớp bản gốc, audit, từ điển dữ liệu, thống kê, 7 biểu đồ, báo cáo HTML/Markdown, notebook |
| 4–12 | Hoàn thành phần kỹ thuật và bản tham khảo | Xử lý/chia tập, SVD, luật/gợi ý, phân lớp, phân cụm/đồ thị, dashboard, báo cáo/slide và gói xem xét; phần nhóm tự thực hiện/xác nhận vẫn chờ |

- Dữ liệu thực tế: 1.000.209 đánh giá; 6.040 người dùng; 3.883 phim trong danh mục; 3.706 phim có đánh giá; 177 phim chưa có đánh giá.
- Không có ô thiếu sau phân tích cú pháp, không có cặp người dùng–phim trùng, khóa tham chiếu hợp lệ; ghép thử không làm tăng số đánh giá.
- 15 mã vùng khác mẫu ZIP Mỹ được ghi nhận là cảnh báo, giữ nguyên dữ liệu; chưa có cơ sở kết luận sai hoặc xóa.
- Nguồn GroupLens gặp lỗi chứng chỉ trên máy hiện tại. Script ưu tiên nguồn gốc, dùng bản sao GitHub cố định theo commit khi cần và bắt buộc khớp SHA-256 do TensorFlow Datasets công bố. URL thực tế và hash lưu trong `data/raw/source_manifest.json`; không tắt xác thực HTTPS.
- Đã kiểm tra imports, tính tương thích thư viện, 6 kiểm tra tự động và đối chiếu tổng số/hash/notebook/7 hình nhúng trong báo cáo.
- Khảo sát dùng toàn bộ dữ liệu chỉ để mô tả D2; chưa chia tập hoặc fit mô hình, không tái sử dụng thống kê toàn bộ làm đặc trưng dự đoán.
- Xem kết quả: `reports/eda_report.html`, `reports/eda_report.md`, `reports/data_quality.json`, `reports/tables/`, `reports/figures/`.
- Câu hỏi nghiệp vụ và tiêu chí định lượng đã có trong bản tham khảo; phân công thực tế, lớp/nhóm và thành viên vẫn cần bổ sung.

## Kết quả triển khai bước 4–12 — 08/12/2026

- Đã ghép/kiểm tra 1.000.209 dòng, không loại hay điền dữ liệu gốc. Tập train/validation/test: 700.148 / 150.029 / 150.032 dòng, không tách nhóm timestamp.
- Đặc trưng train dùng lịch sử trước timestamp hiện tại; validation/test đóng băng train. SVD 64 thành phần giữ 37,33% phương sai ma trận thích train.
- Apriori tham khảo viết từ đầu khớp số đếm/tập mục với mlxtend; chọn 4.012 luật (support 0,08; confidence 0,60; lift ≥1,05), có đủ lift/Kulczynski/IR.
- Bernoulli NB tham khảo chênh xác suất thư viện khoảng 7,44e-15. Logistic chọn bằng 3-fold thời gian có test AUC 0,7306, F1 0,7478; threshold 0,35 chọn trên validation.
- So sánh K-means/phân cấp k=2…6; chọn K-means k=2, silhouette 0,1550 trên 4.807 người dùng đủ lịch sử. Đồ thị 109 nút/363 cạnh có hướng; PageRank tính trên mạng đầy đủ.
- Gợi ý có luật giải thích, loại phim đã đánh giá và fallback. Recall@10 luật 0,05143 so với phổ biến 0,05187: tiêu chí vượt baseline chưa đạt; giữ nguyên kết quả test.
- Dashboard localhost, 5 KPI, bộ lọc và 2 chế độ gợi ý; kiểm tra trình duyệt không có lỗi JavaScript. Demo đổi support/số cụm ghi riêng, không thay bộ kết quả chốt.
- Có 18 biểu đồ chính, 2 notebook, báo cáo 8 chương (PDF 29 trang nội dung/38 trang tổng), DOCX có 3 mục lục/danh mục dạng field, 13 slide và 3 ảnh demo thật.
- 17 kiểm tra thuật toán/rò rỉ/dashboard đạt; kiểm tra riêng nguồn, 1.000.209 dòng sau xử lý, số trang, tiếng Việt, thư viện và artifacts. Xem `reports/delivery_verification.json`.
- `deliverables/PT10_DRAFT_review_bundle.zip` là gói xem xét cục bộ, chưa dùng tên nộp chính thức vì chưa có lớp/nhóm.
- Đây là bản tham khảo có hỗ trợ AI, không xác nhận sinh viên đã tự thực hiện phần bắt buộc. Cần nhóm tự thực hiện/kiểm chứng và xác nhận theo mục 3.5; xem `reports/AI_USAGE.md` và `reports/HANDOVER.md`.
- Còn: thông tin nhóm/MSSV/đóng góp/chữ ký; xác nhận mô phỏng xử lý thiếu; diễn tập với thành viên; lịch nộp và nộp chính thức. Không đánh dấu các việc này đã hoàn thành.

## 1. Mục tiêu và phạm vi

Xây dựng một dự án phân tích dữ liệu MovieLens 1M theo CRISP-DM, có kết quả tái lập và dashboard gợi ý phim có giải thích.

| Mã | Câu hỏi nghiệp vụ | Phương pháp | Đầu ra |
|---|---|---|---|
| Q1 | Phim nào thường được người dùng thích cùng nhau? | Luật kết hợp | Tập mục phổ biến, ít nhất 5 luật được diễn giải, cơ chế gợi ý |
| Q2 | Có những nhóm khán giả nào theo sở thích thể loại? | Phân cụm | So sánh thuật toán, chân dung cụm, gợi ý phục vụ từng nhóm |
| Q3 | Có dự đoán được người dùng thích một phim không? | Phân lớp | Mô hình cơ sở, ít nhất 2 phương pháp khác họ, đánh giá và phân tích lỗi |
| Q4 | Phim nào giữ vai trò trung tâm trong mạng quan hệ sở thích? | Đồ thị | Định nghĩa quan hệ, mạng phim và bảng độ trung tâm |

### 1.1. Phạm vi bắt buộc

- Tích hợp dữ liệu đánh giá, người dùng, phim; thống kê và báo cáo sức khỏe dữ liệu trước/sau xử lý.
- Tổng quát hóa thể loại và nhóm tuổi; chuẩn hóa điểm theo người dùng; biểu diễn ma trận thưa và giảm chiều SVD.
- Tự lập trình Apriori hoặc FP-growth; đối chiếu với `mlxtend`.
- Phân lớp thích/không thích bằng ít nhất 2 phương pháp khác họ; ít nhất 1 thuật toán tự cài thuộc nhóm được PDF cho phép; so với mô hình cơ sở.
- Phân cụm bằng ít nhất 2 thuật toán; chuẩn hóa; đánh giá elbow và silhouette; diễn giải từng cụm.
- Đồ thị phim tương đồng, quan hệ giữa phim và phim trung tâm.
- Ít nhất 10 biểu đồ lập trình trong báo cáo; dashboard một màn hình có 3–5 chỉ số chính, bộ lọc và biểu đồ nghiệp vụ.
- Báo cáo, mã nguồn, dữ liệu theo quy định, dashboard, slide và bảng phân công.

### 1.2. Phần mở rộng và giới hạn phạm vi

- **Mở rộng trong PDF:** đánh giá gợi ý theo thời gian, dùng đánh giá cũ để gợi ý và đánh giá mới để kiểm tra.
- **Đề xuất áp dụng ngay:** chia dữ liệu theo thời gian để có thiết kế đánh giá nhất quán; đây là lựa chọn của dự án, không phải yêu cầu thời gian bắt buộc của PT10.
- **Đề xuất bổ sung:** Precision@K, Recall@K, độ bao phủ và so sánh với gợi ý phim phổ biến.
- Chưa đưa đăng nhập, ứng dụng di động, thanh toán, deep learning, microservice hoặc triển khai lên máy chủ vào phạm vi chính.

## 2. Yêu cầu kỹ thuật và tiêu chí nghiệm thu

| Mã | Yêu cầu | Bằng chứng nghiệm thu |
|---|---|---|
| R01 | D1: xác định người sử dụng kết quả, ít nhất 3 câu hỏi đo được, tiêu chí định lượng, loại phân tích và lý do chọn CRISP-DM | Bảng câu hỏi–phương pháp–độ đo; tiêu chí chốt trước thực nghiệm cuối |
| R02 | D2: nguồn, giấy phép, kích thước, kiểu dữ liệu, thang đo, thống kê mô tả, phân cấp khái niệm | Từ điển dữ liệu; bảng thống kê; báo cáo sức khỏe và biểu đồ |
| R03 | D3: làm sạch, tích hợp, chuyển hóa, giảm chiều, số liệu trước/sau và lý do xử lý | Nhật ký xử lý; kiểm tra ghép bảng; đặc trưng đầu ra; kết quả SVD |
| R04 | D4a: một giao dịch/người dùng, gồm phim được chấm từ 4 sao | Tài liệu định nghĩa giao dịch, ví dụ mẫu, số người dùng và số mục |
| R05 | Tự cài Apriori hoặc FP-growth và đối chiếu thư viện | Mã tự cài, giả mã, kiểm tra tập mục và support trên cùng dữ liệu |
| R06 | Khảo sát support/confidence; đánh giá lift, Kulczynski và IR; diễn giải ít nhất 5 luật | Bảng khảo sát ngưỡng; bảng luật; diễn giải và hạn chế từng luật |
| R07 | D4b: ít nhất 2 phương pháp khác họ, ít nhất 1 tự cài, so với mô hình cơ sở | Bảng kết quả baseline/mô hình; đối chiếu thuật toán tự cài |
| R08 | Chia train/test trước tiền xử lý có học; kiểm định chéo chọn tham số | Sơ đồ chia tập; cấu hình fold; kiểm tra không dùng test để chọn tham số |
| R09 | Ma trận nhầm lẫn, precision, recall, F1, ROC–AUC và phân tích lỗi | Bảng metrics, ROC/PR, ví dụ dự đoán sai và giải thích |
| R10 | D4c: chuẩn hóa, so sánh ít nhất 2 thuật toán phân cụm; elbow, silhouette; chân dung cụm | Bảng so sánh, đồ thị đánh giá, quy mô và sở thích mỗi cụm |
| R11 | D4c của PT10: xây đồ thị phim và phân tích phim trung tâm | Quy tắc tạo cạnh/trọng số, bảng centrality, biểu đồ mạng |
| R12 | Ít nhất 10 biểu đồ lập trình; tiêu đề nêu kết luận, nhãn/đơn vị phù hợp | Danh mục hình; mỗi hình có 1–2 câu diễn giải |
| R13 | Dashboard một màn hình, 3–5 KPI, bộ lọc, biểu đồ nghiệp vụ, gợi ý phim | Thao tác trực tiếp; ảnh/video; kết quả thống nhất với artifacts |
| R14 | Trả lời đủ câu hỏi nghiệp vụ bằng số liệu; khuyến nghị và hạn chế | Ma trận câu hỏi–kết quả–hành động; đối chiếu tiêu chí D1 |
| R15 | Mã chạy lại từ đầu đến cuối; README, requirements, random_state | Chạy sạch theo README; ghi cấu hình và phiên bản dữ liệu |

Các giá trị ngưỡng chất lượng chưa được PDF ấn định. Nhóm phải chốt mục tiêu D1 sau khảo sát ban đầu, trước lựa chọn mô hình cuối; không điều chỉnh mục tiêu để khớp kết quả test.

## 3. Công nghệ và cấu trúc đề xuất

### 3.1. Công nghệ

- Python; `pandas`, `NumPy`, `SciPy` cho dữ liệu và ma trận thưa.
- `scikit-learn` cho pipeline, mô hình đối chiếu, SVD, phân cụm và metrics.
- `mlxtend` để đối chiếu khai phá tập mục/luật; `NetworkX` cho đồ thị.
- `Plotly` và/hoặc `Matplotlib`, `Seaborn` cho biểu đồ.
- `Streamlit` cho dashboard; notebook/script cho thực nghiệm kỹ thuật.
- `pytest` cho kiểm tra thuật toán tự cài và các ranh giới dữ liệu quan trọng.
- Chốt phiên bản thư viện sau khi chạy được môi trường đầu tiên; ghi rõ trong `requirements.txt`.
- Môi trường đã kiểm chứng: Python 3.12.10 trong `.venv`; imports thành công; phiên bản thư viện chốt trong `requirements.txt`, thông tin thực tế ở `reports/environment.json`.

### 3.2. Cấu trúc thư mục

```text
tqhdl/
  README.md
  requirements.txt
  config.yaml
  data/
    raw/                 # Dữ liệu gốc, chỉ đọc trong pipeline
    processed/           # Bảng sạch, chia tập, đặc trưng
  src/
    data/                # Tải/đọc/kiểm tra/ghép/chia tập
    features/            # Lịch sử, mã hóa, chuẩn hóa, SVD
    association/         # Thuật toán tự cài, luật, metrics
    classification/      # Thuật toán tự cài, baseline, huấn luyện
    clustering/          # Hồ sơ thể loại, chọn và diễn giải cụm
    graph/               # Tạo mạng, centrality
    recommendation/      # Áp dụng luật, xếp hạng, fallback
    evaluation/          # Đánh giá, bảng kết quả
  scripts/               # Các bước chạy được và pipeline đầu cuối
  notebooks/             # Khám phá và minh họa đổi tham số
  app/                   # Dashboard
  tests/                 # Kiểm tra có ý nghĩa về tính đúng
  artifacts/             # Luật, mô hình, cụm, mạng, metadata
  reports/
    figures/
    tables/
    report.docx
    report.pdf
    slides.pptx
  demo/                  # Kịch bản, ảnh, video tối đa 3 phút
```

Các thư mục, pipeline, mô hình, dashboard và tài liệu tham khảo DOCX/PDF/PPTX đã được tạo. Dữ liệu gốc/đã xử lý và artifacts được giữ cục bộ; bộ nộp chính thức còn phụ thuộc thông tin nhóm và xác nhận học thuật.

## 4. Thiết kế dữ liệu và phòng tránh rò rỉ

### 4.1. Nguồn và kiểm tra đầu vào

- MovieLens 1M từ GroupLens; đọc README và điều kiện sử dụng trước khi tải hoặc đóng gói dữ liệu.
- Ba tệp chính: `ratings.dat`, `users.dat`, `movies.dat`; kiểm tra dấu phân cách `::` và encoding tên phim.
- Ratings: `UserID`, `MovieID`, `Rating`, `Timestamp`.
- Users: `UserID`, `Gender`, `Age`, `Occupation`, `Zip-code`.
- Movies: `MovieID`, `Title`, `Genres`.
- Kiểm tra khóa chính, khóa ngoại, bản ghi trùng, điểm ngoài 1–5, timestamp lỗi, thể loại rỗng và số dòng sau mỗi phép ghép.
- Nhận diện mã nhóm tuổi và nghề nghiệp; không coi mã là tuổi chính xác hoặc đại lượng liên tục.
- Tách thể loại đa nhãn; giữ bảng đánh giá gốc một dòng/một đánh giá để tránh nhân đôi thống kê khi explode thể loại.
- Ghi nhận thiếu/trùng/ngoại lệ thực tế, lý do và số lượng ảnh hưởng của từng cách xử lý.
- Yêu cầu PDF về so sánh ít nhất 2 cách xử lý thiếu ở cột quan trọng: thực hiện khi có thiếu phù hợp. Nếu không có, báo cáo rõ và xác nhận cách đáp ứng với giảng viên; không giả mạo thiếu trong dữ liệu gốc. Thử nghiệm che dữ liệu chỉ được trình bày là thí nghiệm mô phỏng riêng nếu được sử dụng.

### 4.2. Chia tập đề xuất

1. Chuẩn hóa định dạng và kiểm tra hợp lệ bằng các quy tắc cố định.
2. Chọn mốc thời gian toàn cục để chia train/validation/test, tỷ lệ mục tiêu khoảng 70/15/15; không tách các bản ghi cùng timestamp qua một mốc. Báo cáo tỷ lệ thực tế.
3. Dùng kiểm định chéo theo thời gian trên train để chọn tham số phân lớp; số fold dự kiến 3–5 tùy quy mô và chi phí.
4. Dùng validation để chọn ngưỡng luật, cấu hình gợi ý và chốt quyết định mô hình.
5. Sau khi chốt, có thể fit lại trên train + validation; chỉ đánh giá test ở bước cuối, không dùng kết quả test để chỉnh tham số.
6. Mỗi fold phải fit tiền xử lý và thống kê trên phần huấn luyện của fold đó; không tái sử dụng transformer fit trên toàn bộ dữ liệu.

### 4.3. Nhãn và đặc trưng

- Nhãn phân lớp: `liked = 1` khi điểm gốc ≥4; `liked = 0` khi điểm gốc 1–3. Chỉ tạo nhãn từ các đánh giá quan sát được.
- Cặp chưa đánh giá là chưa biết; không mặc định gán nhãn âm.
- Giữ điểm gốc để tạo nhãn và giỏ phim thích; giữ cột chuẩn hóa riêng cho các phân tích phù hợp.
- Chuẩn hóa điểm người dùng bằng thống kê lịch sử được phép dùng; xử lý độ lệch chuẩn bằng 0 theo quy tắc ghi rõ.
- Đặc trưng ứng viên: nhóm tuổi, nghề nghiệp, thể loại, năm phát hành, số đánh giá và sở thích thể loại từ lịch sử.
- Với hàng huấn luyện, đặc trưng lịch sử phải tính từ các đánh giá trước hàng đó, không chứa điểm hiện tại. Xử lý cùng timestamp theo nhóm để không dùng thông tin đồng thời chưa biết.
- Với validation/test, đóng băng thống kê từ tập huấn luyện tương ứng để dễ kiểm chứng. Nếu mô phỏng cập nhật tuần tự, phải mô tả riêng thời điểm nhãn được quan sát.
- Có giá trị dự phòng và cờ nhận diện người dùng/phim chưa có lịch sử; không lấy thống kê tương lai để điền.
- ID dùng để ghép và truy xuất; tránh dùng ID dạng số như một đặc trưng có thứ tự.

### 4.4. Ma trận thưa và SVD

- Xây ma trận người dùng × phim từ lịch sử huấn luyện, lựa chọn rõ điểm chuẩn hóa hoặc tương tác thích làm giá trị.
- Ghi ý nghĩa ô 0/chưa quan sát; không diễn giải chúng thành nhãn không thích.
- Fit SVD trên train; khảo sát số thành phần, phần thông tin giữ lại và ảnh hưởng đến phân tích.
- Với phân cụm phục vụ dashboard, dùng hồ sơ của cùng tập lịch sử đã chốt để nhất quán với luật và mạng phim.
- Phân tích mô tả toàn bộ dữ liệu nếu có phải gắn nhãn rõ; không dùng các thống kê đó trong thực nghiệm dự đoán.

## 5. Các module phân tích

### 5.1. Khai phá luật kết hợp — trọng tâm

- **Lựa chọn đề xuất:** tự cài Apriori, giới hạn độ dài tập mục để kiểm soát chi phí.
- Mỗi người dùng trong tập huấn luyện là một giao dịch các phim có điểm gốc ≥4; khử mục trùng trong mỗi giao dịch.
- Giữ mẫu số support thống nhất là số người dùng có trong tập huấn luyện, kể cả người có giỏ thích rỗng; nếu dùng quy ước khác phải giải thích và đối chiếu trên cùng tập.
- Nếu lọc phim ít lượt thích, ghi ngưỡng và lượng người dùng/mục bị ảnh hưởng; giữ cùng đầu vào khi so thuật toán tự cài với thư viện.
- Đối chiếu frequent itemsets và support với `mlxtend` trên dữ liệu nhỏ trước, sau đó mở rộng.
- Khảo sát support, confidence, số mục tối đa trong luật, thời gian chạy và số luật sinh ra; không chốt ngưỡng chỉ để có nhiều luật.
- Tính support, confidence, lift, Kulczynski và IR; xử lý mẫu số bằng 0 rõ ràng.
- Chọn ít nhất 5 luật từ kết quả thực nghiệm để diễn giải; không tạo kết luận hoặc số liệu minh họa thành phát hiện thật.
- Xuất bảng luật, cấu hình, thời gian chạy và nguồn dữ liệu dùng để khai phá.

### 5.2. Gợi ý có giải thích

1. Nhận người dùng hoặc tập phim đã thích.
2. Tìm luật có toàn bộ vế trái nằm trong lịch sử thích.
3. Thu thập phim vế phải; loại phim đã được đánh giá trong lịch sử, kể cả phim từng chấm thấp.
4. Xếp hạng ứng viên bằng một hàm điểm được mô tả rõ; chọn cách kết hợp confidence/lift/support trên validation.
5. Trả Top-K phim, luật hỗ trợ và câu giải thích ngắn.
6. Nếu không có luật phù hợp, dùng phim phổ biến từ train, có thể lọc theo thể loại; ghi rõ lý do dùng gợi ý dự phòng.

**Đánh giá mở rộng:** so với baseline phổ biến bằng Precision@K, Recall@K, độ bao phủ, cùng cấu hình K và tập ứng viên.

- Tập ứng viên mặc định: phim có trong danh mục huấn luyện, chưa được người dùng đánh giá trong lịch sử đầu vào.
- Tập liên quan: phim mới được người dùng chấm ≥4 trong tập đánh giá và có trong tập ứng viên.
- Báo cáo số người dùng đủ điều kiện, số người bị loại khỏi từng độ đo, người dùng/phim mới và phim ngoài danh mục.
- Không báo Recall@K cho người không có phim liên quan mà không nêu quy ước.
- Nêu giới hạn: phim không xuất hiện trong đánh giá tương lai vẫn có mức yêu thích chưa biết; metrics offline chỉ dựa trên các đánh giá quan sát được.

### 5.3. Phân lớp

- **Đề xuất:** Bernoulli Naïve Bayes tự cài và hồi quy logistic bằng thư viện, thuộc hai họ phương pháp khác nhau.
- Baseline: luôn dự đoán lớp phổ biến nhất; cố định định nghĩa lớp dương là thích ≥4 sao.
- Với Bernoulli NB, đặc trưng cần dạng nhị phân; các ngưỡng rời rạc hóa phải học trên train. Đối chiếu với `BernoulliNB` trên cùng đặc trưng và tham số làm trơn.
- Mỗi mô hình có pipeline phù hợp; mô tả sự khác biệt biểu diễn nếu có để so sánh công bằng.
- Dùng kiểm định chéo chọn tham số trên train; không chỉnh mô hình bằng test.
- Xuất precision, recall, F1, ROC–AUC, confusion matrix, ROC/PR; ghi phân bố lớp và thời gian chạy.
- Phân tích false positive/false negative, ảnh hưởng của lịch sử ít và thể loại; chỉ tuyên bố cải thiện khi có số liệu.
- Nếu không dùng cây quyết định thì không cần dựng cây giả; chọn cách giải thích phù hợp như hệ số logistic và phân tích đặc trưng.

### 5.4. Phân cụm

- Tạo vector sở thích người dùng theo thể loại từ lịch sử; chốt rõ cách tính với phim đa thể loại và cách xử lý người thiếu lịch sử.
- So sánh K-means và phân cụm phân cấp trên cùng tập người dùng và cùng biểu diễn.
- Chuẩn hóa trước phân cụm; khảo sát số cụm khả thi, dùng elbow cho K-means và silhouette để hỗ trợ lựa chọn.
- Nếu lấy mẫu tính silhouette vì chi phí, cố định mẫu và công bố cỡ mẫu.
- Xuất quy mô cụm, hồ sơ thể loại, mức hoạt động và chân dung; chỉ đặt tên cụm sau khi có kết quả.
- Cấu hình chọn cụm không dựa vào nhãn thích/không thích trong test.

### 5.5. Đồ thị phim

- **Đề xuất:** nút là phim, cạnh có hướng A → B từ luật có vế trái và phải đều là một phim; trọng số liên hệ lấy từ lift hoặc độ đo đã chốt.
- Luật nhiều phim ở vế trái vẫn giữ trong bảng luật và cơ chế gợi ý; không tự biến thành các cạnh đôi mà bỏ mất ngữ cảnh.
- Khảo sát ngưỡng để giới hạn cạnh; phân biệt mạng đầy đủ dùng phân tích và mạng con dùng hiển thị.
- Tính số nút/cạnh, bậc vào/ra và PageRank. Nếu dùng trọng số, giải thích ý nghĩa và cách chuyển đổi theo thuật toán.
- Đối chiếu phim trung tâm với độ phổ biến; không đồng nhất phim trung tâm với phim chất lượng cao.
- Xuất bảng nút/cạnh, centrality và biểu đồ mạng có chú giải.

## 6. Dashboard và demo

### 6.1. Bố cục đề xuất

Một màn hình chính gồm:

- 3–5 KPI: số người dùng, số phim, số đánh giá, tỷ lệ đánh giá tích cực, số luật đạt ngưỡng.
- Bộ lọc nhóm tuổi, thể loại hoặc cụm; hiển thị rõ phạm vi dữ liệu đang xem.
- Heatmap thể loại × nhóm tuổi hoặc chân dung cụm.
- Vùng chọn người dùng/phim thích, Top-K gợi ý và lý do.
- Mạng phim rút gọn hoặc phần chi tiết phim liên quan.

Tất cả chỉ số phải thống nhất với phiên bản artifacts. Nếu một chỉ số không thay đổi theo bộ lọc thì phải ghi rõ phạm vi. Chi tiết kỹ thuật và bảng lớn có thể mở riêng; không dồn toàn bộ thực nghiệm vào màn hình nghiệp vụ.

### 6.2. Khả năng nghiệm thu demo

- [x] Mở dashboard được theo README; không cần huấn luyện lại toàn bộ khi mở.
- [x] KPI và bộ lọc hoạt động, biểu đồ phản ánh đúng phạm vi.
- [x] Chọn người dùng/phim thích và nhận danh sách gợi ý thực từ artifacts.
- [x] Xem được luật và lý do cho một phim được gợi ý.
- [x] Không gợi ý lại phim đã đánh giá khi có lịch sử đầu vào.
- [x] Có trạng thái rõ khi không có luật, không có kết quả hoặc người dùng ít lịch sử.
- [x] Xem được chân dung một cụm và quan hệ của một phim.
- [x] Có notebook/script để đổi support hoặc số cụm và chạy lại khi giảng viên yêu cầu.
- [x] Ghi rõ khi chạy trên mẫu phục vụ demo; không dùng kết quả mẫu thay cho số liệu toàn bộ trong báo cáo.

### 6.3. Kịch bản 5 phút đề xuất

| Thời gian | Thao tác | Điều cần giải thích |
|---|---|---|
| 0:00–0:40 | Mở tổng quan | Phạm vi dữ liệu, KPI và câu hỏi nghiệp vụ |
| 0:40–1:30 | Lọc nhóm khán giả | Một phát hiện từ dữ liệu thực |
| 1:30–3:00 | Tạo gợi ý và mở luật | Phim được gợi ý vì lý do gì; ý nghĩa độ đo |
| 3:00–4:00 | Xem cụm hoặc mạng phim | Sở thích nhóm hoặc vai trò phim trung tâm |
| 4:00–5:00 | Thao tác theo câu hỏi | Đổi tham số/chạy đoạn mã nếu được yêu cầu |

Chuẩn bị riêng phần trả lời câu hỏi để linh hoạt thay kịch bản. PDF yêu cầu buổi thi 50 phút: trình bày 15 phút, demo 5 phút, vấn đáp 25 phút, nhận xét 5 phút. Mỗi thành viên trình bày phần mình phụ trách và chuẩn bị 2 câu vấn đáp cá nhân.

## 7. Báo cáo và biểu đồ

### 7.1. Cấu trúc báo cáo bắt buộc

| Phần | Nội dung | Độ dài gợi ý trong PDF |
|---|---|---|
| Phần đầu | Bìa, phân công, tóm tắt 3–5 phát hiện và khuyến nghị có số liệu, mục lục, danh mục hình/bảng | Theo mẫu; tóm tắt khoảng 1 trang |
| Chương 1 | Hiểu nghiệp vụ D1 | 2–3 trang |
| Chương 2 | Hiểu dữ liệu D2 | 4–5 trang |
| Chương 3 | Chuẩn bị dữ liệu D3 | 4–5 trang |
| Chương 4 | Khai phá mẫu và luật D4a | 3–5 trang |
| Chương 5 | Phân lớp và dự đoán D4b | 4–6 trang |
| Chương 6 | Phân cụm và đồ thị D4c | 3–5 trang |
| Chương 7 | Đánh giá và triển khai D5–D6 | 2–3 trang |
| Chương 8 | Kết luận, hướng phát triển | Khoảng 1 trang |
| Tài liệu và phụ lục | Nguồn, hướng dẫn chạy, đoạn mã tự cài, khai báo AI | Theo nội dung |

Tổng nội dung cần đạt 25–35 trang; điều chỉnh độ dài từng chương cho phù hợp, không cộng máy móc mọi mức tối đa.

### 7.2. Danh sách biểu đồ dự kiến

1. Phân bố điểm đánh giá.
2. Phân bố số đánh giá mỗi người dùng.
3. Mức phổ biến phim và tính lệch của dữ liệu.
4. Heatmap thể loại × nhóm tuổi, nêu rõ đang đo điểm trung bình hay tỷ lệ thích và số mẫu.
5. Thông tin giữ lại theo số thành phần SVD.
6. Số luật và thời gian chạy theo ngưỡng support/confidence.
7. Support–confidence với màu hoặc kích thước thể hiện lift.
8. Ma trận nhầm lẫn của mô hình được chọn.
9. ROC/PR và so sánh mô hình phù hợp.
10. Elbow theo số cụm K-means.
11. Silhouette theo cấu hình phân cụm.
12. Hồ sơ sở thích từng cụm.
13. Mạng phim và các phim trung tâm.
14. Nếu làm mở rộng: so sánh chất lượng Top-K với baseline.

Danh sách là đề xuất; báo cáo phải có ít nhất 10 biểu đồ lập trình thực sự có ích, không tăng số lượng bằng hình lặp. Mỗi hình có tiêu đề nêu phát hiện thật, chú thích và 1–2 câu diễn giải. Không tự sinh số liệu hoặc kết luận khi chưa chạy thực nghiệm.

### 7.3. Hình thức và trích dẫn

- A4, Times New Roman 13, giãn dòng 1,3; lề trái 3 cm, phải/trên/dưới 2 cm; số trang giữa chân trang.
- Đánh số hình/bảng theo chương; mục lục tự động; bảng lớn vào phụ lục.
- Mã nguồn trong báo cáo chỉ trích đoạn tự cài, mỗi đoạn không quá 30 dòng; mã đầy đủ bàn giao trong source.
- Tài liệu tham khảo IEEE hoặc APA, ít nhất nguồn dữ liệu và tài liệu [1], [2] của học phần.
- Khai báo AI theo mục 3.5: công cụ, mục đích, phần áp dụng. PDF quy định không dùng AI sinh toàn bộ phần phải tự lập trình hoặc phần diễn giải kết quả; nhóm tự thực hiện và giải thích các phần này.

## 8. Kế hoạch triển khai theo 6 giai đoạn

Mỗi giai đoạn dự kiến khoảng một tuần, điều chỉnh theo nhân lực và lịch thi. Mục tiêu hoàn tất bản bàn giao trước mốc bắt buộc 7 ngày trước thi.

| Giai đoạn | Công việc | Đầu ra | Điều kiện hoàn tất |
|---|---|---|---|
| G1 — Khởi tạo, nghiệp vụ, khám phá | Kiểm tra Python; tạo môi trường; đọc giấy phép; tải dữ liệu; mô tả dữ liệu; chốt câu hỏi; phân công; kiểm tra chất lượng | Khung repo, môi trường, từ điển dữ liệu, D1/D2, đề xuất tiêu chí định lượng | Đọc đủ 3 bảng; biết chất lượng dữ liệu và phạm vi; chốt thiết kế chia tập |
| G2 — Pipeline dữ liệu | Tích hợp, làm sạch, phân cấp; chia tập; đặc trưng lịch sử; chuẩn hóa; ma trận thưa; SVD | Script xử lý, tập dữ liệu và metadata, báo cáo D3 | Không nhân đôi đánh giá; không rò rỉ; có số liệu trước/sau và quy tắc xử lý |
| G3 — Luật và gợi ý | Nhóm tự cài Apriori; đối chiếu; khảo sát ngưỡng; sinh luật; xếp hạng và fallback | Module luật/gợi ý, bảng luật, ít nhất 5 luật để diễn giải, bản thảo D4a | Đối chiếu đạt; giải thích được luật và lý do gợi ý; kiểm soát chi phí chạy |
| G4 — Phân lớp | Tạo baseline; nhóm tự cài NB; đối chiếu; logistic; CV chọn tham số; phân tích lỗi | Bảng mô hình, metrics, biểu đồ, bản thảo D4b | Ít nhất 2 họ phương pháp; đối chiếu đạt; test chưa bị dùng để chọn mô hình |
| G5 — Phân cụm, đồ thị, dashboard | Tạo hồ sơ sở thích; 2 thuật toán cụm; elbow/silhouette; mạng phim; kết nối dashboard | Artifacts cụm/mạng; dashboard; bản thảo D4c | Có chân dung cụm, centrality; lọc và gợi ý chạy đúng; không cần fit khi mở app |
| G6 — Đánh giá cuối và bàn giao | Chốt cấu hình; chạy pipeline cuối; đánh giá test; hoàn thiện ≥10 hình và báo cáo; slide; video; diễn tập | Bộ nộp chính thức và biên bản kiểm tra | Chạy sạch theo README; số liệu đồng nhất; đúng định dạng và hạn nộp |

### 8.1. Phụ thuộc và công việc có thể làm đồng thời

- G2 phụ thuộc G1; G3 và G4 phụ thuộc hợp đồng dữ liệu G2.
- Khi dữ liệu G2 ổn định, thành viên có thể thực hiện luật, phân lớp, phân cụm/đồ thị đồng thời theo phân công; đây là phân công dự án, không phải yêu cầu khởi chạy agent.
- Khung dashboard có thể dựng sớm với hợp đồng dữ liệu; chỉ dùng dữ liệu giả để thử bố cục khi gắn nhãn rõ, và thay bằng kết quả thật trước nghiệm thu.
- Viết chương báo cáo ngay khi có kết quả từng giai đoạn, không dồn tất cả vào G6.
- Chỉ chốt dashboard và đánh giá cuối sau khi artifacts và cấu hình được đóng băng.

### 8.2. Phân công đề xuất cho nhóm 4 người

| Thành viên | Phần lập trình chính | Trách nhiệm kèm theo |
|---|---|---|
| A | D3: pipeline và đặc trưng | D1/D2, chất lượng dữ liệu, kiểm tra rò rỉ |
| B | D4a: Apriori và gợi ý | Đối chiếu luật, khảo sát ngưỡng, giải thích gợi ý |
| C | D4b: phân lớp | Thuật toán tự cài, CV, metrics, phân tích lỗi |
| D | D4c: phân cụm và đồ thị | Chân dung cụm, mạng phim, tích hợp dashboard |

Mọi người cùng rà soát báo cáo, demo và các phát hiện chính. Nếu nhóm 3 người, gộp nhiệm vụ có cân nhắc khối lượng. Mỗi người phải lập trình ít nhất một phần D3/D4a/D4b/D4c; không phân công một người chỉ làm slide. Tỷ lệ đóng góp phải phản ánh thực tế và tổng bằng 100%.

## 9. Kiểm tra và quản lý rủi ro

### 9.1. Kiểm tra có ý nghĩa

- Dữ liệu: khóa/giá trị hợp lệ, phép ghép không nhân dòng, timestamp tuân thủ mốc chia tập.
- Rò rỉ: thêm một đánh giá tương lai không được làm thay đổi đặc trưng lịch sử trước đó; hàng hiện tại không dùng nhãn của chính nó.
- Apriori: dữ liệu nhỏ biết trước kết quả, ngưỡng biên, giỏ rỗng, mục trùng; đối chiếu frequent itemsets/support với thư viện.
- Metrics luật: kiểm tra bằng bảng đếm tính tay, bao gồm quy tắc xử lý mẫu số 0.
- NB: đối chiếu xác suất/dự đoán trên cùng đặc trưng nhị phân và tham số; kiểm tra lớp hiếm và đặc trưng chưa xuất hiện.
- Gợi ý: loại phim đã đánh giá, đúng điều kiện vế trái, Top-K không trùng và fallback rõ ràng.
- Dashboard: smoke test mở app, lọc, xem luật, gợi ý, trạng thái rỗng; không viết test chỉ để sao chép bố cục.
- Tái lập: chạy pipeline sạch theo README; ghi seed, cấu hình, phiên bản thư viện, mốc chia tập và metadata artifacts.

### 9.2. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Apriori sinh quá nhiều ứng viên | Khảo sát trên mẫu trước; tăng support có căn cứ; giới hạn độ dài; lọc phim ít lượt thích và báo cáo ảnh hưởng |
| Không có đủ luật hữu ích | Kiểm tra giỏ và ngưỡng; báo cáo số liệu; không tạo luật giả hoặc hạ ngưỡng chỉ để đủ số |
| Phim phổ biến chi phối luật | Xem lift, Kulczynski, IR và đối chiếu baseline phổ biến |
| Lịch sử thưa, người dùng/phim mới | Giá trị dự phòng, cờ thiếu lịch sử, fallback; báo cáo riêng chất lượng/độ bao phủ |
| Không có dữ liệu thiếu để so sánh cách điền | Ghi kết quả audit; xác nhận cách đáp ứng với giảng viên; không làm sai lệch dữ liệu gốc |
| Dashboard chậm | Nạp artifacts đã tính; cache; giới hạn số cạnh hiển thị; giữ notebook/script thực nghiệm riêng |
| Lẫn phiên bản giữa báo cáo và demo | Dùng một bộ artifacts có metadata; sinh bảng/hình từ cùng lần chạy |
| Điểm test thấp | Phân tích lỗi và hạn chế trung thực; không điều chỉnh tham số bằng test |
| Thiếu phần tự cài hoặc thành viên không giải thích được | Dành thời gian tự thực hiện, đối chiếu, review nội bộ và vấn đáp thử |

## 10. Checklist bàn giao

- [x] Báo cáo DOCX và PDF 25–35 trang nội dung, đủ 8 chương.
- [x] Ít nhất 3 câu hỏi nghiệp vụ được trả lời bằng số liệu; tiêu chí D1 có đánh giá đạt/chưa đạt.
- [x] Sức khỏe dữ liệu trước/sau; quyết định xử lý có lý do và lượng ảnh hưởng.
- [ ] Apriori/FP-growth tự cài theo yêu cầu tác giả của học phần: có mã/bản diễn giải tham khảo và đối chiếu kỹ thuật; chờ nhóm tự thực hiện/kiểm chứng theo mục 3.5.
- [ ] Hai họ phân lớp, baseline/CV/metrics/lỗi đã có; phần nhóm tự cài theo quy định AI cần nhóm tự thực hiện/kiểm chứng.
- [x] Ít nhất 2 thuật toán phân cụm; chuẩn hóa, elbow/silhouette và chân dung cụm.
- [x] Đồ thị phim, độ trung tâm và phát hiện có ý nghĩa.
- [x] Ít nhất 10 biểu đồ lập trình, tiêu đề và diễn giải theo quy định.
- [x] Dashboard một màn hình có 3–5 KPI, bộ lọc và gợi ý hoạt động.
- [x] Notebook/script sẵn sàng chạy lại đoạn mã, đổi support hoặc số cụm theo yêu cầu.
- [x] Source chạy đầu cuối, README, requirements và cấu hình tái lập.
- [x] Dữ liệu gốc hoặc phương án tải theo quy định và giấy phép; dữ liệu đã xử lý.
- [x] Mã dashboard và ảnh chụp hoặc video không quá 3 phút.
- [ ] Slide không quá 15 trang; bảng phân công, đánh giá đóng góp theo yêu cầu.
- [x] Trích dẫn đầy đủ; khai báo sử dụng AI.
- [ ] Diễn tập 15 phút trình bày + 5 phút demo; mọi thành viên chuẩn bị vấn đáp.
- [ ] Đóng gói `BCCD_004759_<Lớp>_Nhom<XX>_PT10.zip`, kiểm tra trên môi trường sạch.
- [ ] Nộp chậm nhất 7 ngày trước buổi thi; điền ngày cụ thể khi có lịch.

### Các lỗi cần ngăn chặn theo mục 8.4 của PDF

- Rò rỉ dữ liệu: tiêu chí A4 ở mức Chưa đạt.
- Thiếu phần tự lập trình: tiêu chí tương ứng A3/A4 không vượt mức Đạt.
- Bỏ D4a, D4b hoặc D4c: tiêu chí tương ứng 0 điểm.
- Không tái lập được kết quả từ mã nộp: phần A có thể bị trừ tối đa 2 điểm.
- Nộp muộn: trừ 0,5 điểm phần A/ngày; quá 3 ngày không được dự thi.
