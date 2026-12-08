# Bàn giao kỹ thuật PT10

Đã triển khai bước 4–12 của kế hoạch ở mức **bản tham khảo kỹ thuật có hỗ trợ AI**, sau môi trường và khảo sát dữ liệu của bước 2–3.

## Sản phẩm có thể mở và chạy

- `app/dashboard.py`: Streamlit, 5 KPI, lọc tuổi/cụm/thể loại, gợi ý theo người dùng hoặc phim thích, giải thích luật và xem kết quả kiểm chứng.
- `data/processed/`: bảng tích hợp và train/validation/test, chuẩn hóa mô tả, ma trận thưa.
- `artifacts/`: mô hình và lựa chọn, luật, lịch sử train, cụm, mạng và khóa đánh giá test.
- `reports/report.docx`, `reports/report.pdf`: 8 chương; PDF 29 trang nội dung, 38 trang tổng gồm phần đầu/tài liệu/phụ lục.
- `reports/slides.pptx`: 13 slide, đã mở và xuất ảnh bằng PowerPoint.
- `reports/figures/`: 18 biểu đồ chính; report dùng trên 10 biểu đồ lập trình.
- `demo/`: 3 ảnh dashboard thật, metadata và kịch bản 5 phút.
- `notebooks/02_pipeline_demo.ipynb`: xem kết quả và chạy minh họa đổi support.
- `deliverables/PT10_DRAFT_review_bundle.zip`: gói xem xét cục bộ, sau khi chạy package script; không đưa lên Git như dữ liệu công khai.

## Kết quả cần nắm

- Apriori chọn 4.012 luật, support 0,08, confidence 0,60, lift ≥1,05; đối chiếu tập mục/số đếm với thư viện đạt.
- Bernoulli NB tham khảo và thư viện chênh xác suất tối đa khoảng 7,44e-15 trên validation.
- Logistic chọn bằng 3-fold thời gian đạt AUC test 0,7306; F1 0,7478. Ngưỡng 0,35 chọn bằng validation.
- K-means k=2, silhouette 0,1550; 4.807 người dùng đủ 5 phim thích. Mạng luật có 109 nút và 363 cạnh.
- Recall@10 gợi ý luật 0,05143, phổ biến 0,05187; tiêu chí vượt baseline **chưa đạt**. Không chỉnh cấu hình bằng test.
- Kiểm tra thuật toán/rò rỉ/dashboard: 17 kiểm tra tự động; nguồn, tổng số và bộ tài liệu có kiểm chứng riêng.

## Việc nhóm cần tự hoàn thiện trước nộp chính thức

1. Điền lớp, nhóm, thành viên, MSSV và ngày thi vào `project_info.json`; cập nhật đóng góp thực tế và chữ ký.
2. Theo mục 3.5, nhóm phải tự thực hiện phần tự lập trình và diễn giải; bản hiện tại có hỗ trợ AI trong các phần đó. Xác nhận cách sử dụng với giảng viên, tự kiểm chứng và không gán tác giả giả.
3. Dữ liệu gốc không thiếu. Thí nghiệm che 5% chỉ là mô phỏng trên train; xác nhận với giảng viên cách đáp ứng yêu cầu so sánh xử lý thiếu.
4. Diễn tập 15 phút trình bày, 5 phút demo và vấn đáp; chưa có bằng chứng nhóm đã diễn tập.
5. Xác nhận ngày nộp chậm nhất 7 ngày trước thi. Khi có lớp/nhóm, package script mới tạo đúng mẫu tên ZIP.
6. Giữ nguyên thông tin tiêu chí chưa đạt; cải tiến tiếp cần giao thức đánh giá mới vì test hiện tại đã được xem.

DOCX có mục lục/danh mục bằng field với kết quả cache từ số trang PDF chuẩn. Word có thể phân trang khác theo máy; kiểm tra lại khi chỉnh DOCX. PDF là bản phân trang đã kiểm chứng. Tài liệu hiện là bản nháp tham khảo, không phải xác nhận đủ điều kiện nộp học phần.

## Bản báo cáo cập nhật theo yêu cầu mới

Bổ sung mục 4.5 về hàm xếp hạng và fallback, mục 5.5 về nguyên lý mô hình; diễn giải 5 luật từ số đếm thực, ví dụ dự đoán sai, chân dung cụm và các phim trung tâm. PDF đã kiểm tra đủ 8 chương, mục lục, hình/bảng, không có trang trắng hoặc chữ vượt mép trang. Thông tin thành viên còn trống; toàn bộ số liệu đánh giá và dấu vân tay test giữ nguyên.
