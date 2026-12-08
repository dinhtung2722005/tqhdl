# PT10 — Phân tích hành vi xem phim và gợi ý dựa trên luật kết hợp

**Bản tham khảo kỹ thuật có hỗ trợ AI; cần nhóm kiểm chứng trước khi nộp.**

## PHÂN TÍCH HÀNH VI XEM PHIM VÀ GỢI Ý DỰA TRÊN LUẬT KẾT HỢP

TRƯỜNG ĐẠI HỌC ĐIỆN LỰC — KHOA CÔNG NGHỆ THÔNG TIN

BÁO CÁO CHUYÊN ĐỀ — PHÂN TÍCH VÀ TRỰC QUAN HÓA DỮ LIỆU

HỌC PHẦN 004759 — ĐỀ TÀI PT10

Lớp: ................................    Nhóm: ................

BẢN THAM KHẢO KỸ THUẬT CÓ HỖ TRỢ AI — nhóm kiểm chứng và hoàn thiện trước khi nộp.

Dữ liệu: MovieLens 1M (GroupLens). Bản báo cáo cập nhật ngày 08/12/2026.

Giảng viên hướng dẫn: ........................................................

Sinh viên thực hiện / MSSV: xem bảng phân công ở Phụ lục C.

## TÓM TẮT DÀNH CHO NGƯỜI QUẢN LÝ

Dự án khảo sát 1,000,209 đánh giá của 6,040 người dùng cho 3,883 phim trong danh mục. Có 177 phim chưa có đánh giá; chưa đánh giá không đồng nghĩa không thích.

Cấu hình khai phá chọn bằng validation tạo 4,012 luật trên 4,870 giỏ người dùng train. Gợi ý có thể trình bày phim nào trong lịch sử đã kích hoạt luật, cùng support, confidence, lift, Kulczynski và IR.

Phân lớp logistic đạt ROC-AUC 0.7306, F1 0.7478 với ngưỡng 0.35 đã chọn trên validation. Kết quả chỉ áp dụng cho các đánh giá quan sát được trong thiết kế thời gian này.

K-means với 2 cụm có silhouette 0.1550. Hai chân dung chính được đặt tên từ thể loại có tỷ trọng cao, không coi chúng là nhóm sở thích tuyệt đối hay ổn định vĩnh viễn.

Recall@10 của luật là 0.0514; baseline phổ biến là 0.0519. Tiêu chí vượt baseline chưa đạt. Đề xuất dùng luật để giải thích, giữ cơ chế phổ biến dự phòng và đánh giá trên một đợt dữ liệu mới trước khi triển khai thật.

Báo cáo ghi rõ kết quả chưa đạt, giới hạn dữ liệu, phạm vi hỗ trợ AI và phần nhóm cần tự kiểm chứng theo mục 3.5 của hướng dẫn học phần.

## MỤC LỤC

- Chương 1. Hiểu nghiệp vụ — bối cảnh và câu hỏi — trang 6
- Chương 2. Hiểu dữ liệu — nguồn và thang đo — trang 8
- Chương 3. Chuẩn bị dữ liệu — tích hợp và kiểm soát chất lượng — trang 13
- Chương 4. Khai phá luật — giao dịch và Apriori — trang 17
- Chương 5. Phân lớp — phương pháp và thiết kế thực nghiệm — trang 22
- Chương 6. Phân cụm — biểu diễn và chọn số cụm — trang 27
- Chương 7. Triển khai — dashboard và thao tác demo — trang 31
- Chương 8. Kết luận và hướng phát triển — trang 34
- TÀI LIỆU THAM KHẢO — trang 35
- PHỤ LỤC A. Chạy lại và cấu hình thực nghiệm — trang 36
- PHỤ LỤC B. Trích đoạn thuật toán viết từ đầu — trang 37
- PHỤ LỤC C. Phân công và khai báo hỗ trợ AI — trang 38

## DANH MỤC HÌNH

- Hình 2.1. Phân bố điểm; mẫu số là các đánh giá quan sát được. — trang 10
- Hình 2.2. Số đánh giá mỗi người dùng. — trang 11
- Hình 2.3. Số đánh giá mỗi phim trong danh mục, gồm phim chưa được đánh giá. — trang 11
- Hình 2.4. Tỷ lệ thích (%) theo thể loại và mã nhóm tuổi; số mẫu nằm trong bảng CSV đi kèm. — trang 12
- Hình 3.1. Thông tin giữ lại khi giảm chiều ma trận thích trong train. — trang 16
- Hình 4.1. Ảnh hưởng của ngưỡng và Recall@10 validation; lựa chọn không dựa vào test. — trang 18
- Hình 4.2. Support–confidence và lift của các luật đạt ngưỡng. — trang 19
- Hình 5.1. Ma trận nhầm lẫn; trục thực tế và dự đoán được ghi rõ. — trang 23
- Hình 5.2. ROC và PR của các mô hình trên cùng tập test. — trang 24
- Hình 5.3. Các hệ số có trị tuyệt đối lớn trong logistic. — trang 25
- Hình 6.1. Elbow và silhouette trên cùng tập hồ sơ người dùng train. — trang 27
- Hình 6.2. Tỷ trọng thể loại trung bình trong từng cụm (%). — trang 28
- Hình 6.3. Phép chiếu PCA phục vụ minh họa; không phải không gian dùng tính silhouette. — trang 29
- Hình 6.4. Mạng con hiển thị; nhãn là MovieID, tên đầy đủ trong bảng centrality. — trang 30
- Hình 7.1. Màn hình thực tế của dashboard tại độ phân giải 1600×1050. — trang 31
- Hình 7.2. So sánh luật và phổ biến trên cùng ứng viên và tập người dùng đủ điều kiện. — trang 32

## DANH MỤC BẢNG

- Bảng 1.1. Chương 1. Hiểu nghiệp vụ — bối cảnh và câu hỏi — trang 6
- Bảng 1.2. 1.2. Quy trình CRISP-DM và tiêu chí thành công — trang 7
- Bảng 2.1. Chương 2. Hiểu dữ liệu — nguồn và thang đo — trang 8
- Bảng 2.2. 2.2. Báo cáo sức khỏe dữ liệu gốc — trang 9
- Bảng 3.1. Chương 3. Chuẩn bị dữ liệu — tích hợp và kiểm soát chất lượng — trang 13
- Bảng 3.2. 3.2. Chia theo thời gian và ranh giới thông tin — trang 14
- Bảng 3.3. 3.3. Chuẩn hóa điểm và thí nghiệm thiếu có kiểm soát — trang 15
- Bảng 4.1. Chương 4. Khai phá luật — giao dịch và Apriori — trang 17
- Bảng 5.1. Chương 5. Phân lớp — phương pháp và thiết kế thực nghiệm — trang 22
- Bảng 5.2. 5.2. Kết quả phân lớp trên test giữ riêng — trang 23
- Bảng 5.3. 5.4. Phân tích lỗi và giải thích đặc trưng — trang 25
- Bảng 6.1. 6.2. Chân dung các nhóm khán giả — trang 28
- Bảng 6.2. 6.4. Đồ thị phim và phim trung tâm — trang 30
- Bảng 7.1. 7.3. Đối chiếu mục tiêu, khuyến nghị và hạn chế — trang 33
- Bảng 10.1. PHỤ LỤC C. Phân công và khai báo hỗ trợ AI — trang 38

## Chương 1. Hiểu nghiệp vụ — bối cảnh và câu hỏi

Người sử dụng kết quả là nhóm vận hành nội dung và phân tích của một dịch vụ xem phim giả định. Họ cần hiểu các sở thích đồng xuất hiện, mô tả nhóm khán giả và kiểm tra khả năng dự đoán một đánh giá tích cực. Đây là bài toán học thuật, chưa đo tác động kinh doanh trên người dùng thật.

Đơn vị quan sát chính là một đánh giá người dùng–phim. Mỗi người dùng tạo một giỏ các phim được chấm từ 4 sao; giỏ này không thể hiện thứ tự xem hoặc việc mua phim. Các quan hệ được tìm thấy phản ánh đồng sở thích trong mẫu khảo sát.

Mỗi phương pháp được gắn với câu hỏi cụ thể. Khai phá luật phục vụ giải thích gợi ý; phân cụm hỗ trợ mô tả khán giả; phân lớp hỗ trợ đánh giá tín hiệu dự đoán; đồ thị tóm tắt cấu trúc quan hệ giữa phim.

Bảng 1.1. Chương 1. Hiểu nghiệp vụ — bối cảnh và câu hỏi

Mã,Câu hỏi,Đầu ra,Đánh giá

Q1,Phim thường được thích cùng nhau?,Luật + Top-K,"Support/lift, Recall@10"

Q2,Những nhóm khán giả nào?,Phân cụm,Silhouette + chân dung

Q3,Dự đoán đánh giá ≥4 sao?,Phân lớp,"AUC, F1, PR"

Q4,Phim trung tâm trong mạng?,Đồ thị luật,Bậc + PageRank



## 1.2. Quy trình CRISP-DM và tiêu chí thành công

CRISP-DM được chọn vì nối câu hỏi nghiệp vụ với dữ liệu, chuẩn bị, mô hình, đánh giá và triển khai. Các bước có thể lặp lại trên train/validation. Test được giữ riêng; không sửa ngưỡng sau khi xem kết quả test để biến một tiêu chí chưa đạt thành đạt.

Các mục tiêu định lượng sau đã được ghi trong config.yaml trước đánh giá cuối. Chúng là mục tiêu do dự án đề xuất, không phải ngưỡng do giảng viên ấn định. Phân biệt tiêu chí chất lượng kết quả với yêu cầu kỹ thuật như tự cài và đối chiếu thư viện.

Kiểm định chéo tiến dần theo nhóm timestamp tránh chia cùng thời điểm qua hai phía. Các fold có số nhóm thời gian gần nhau, nhưng dữ liệu đánh giá phân bố không đều theo lịch; không diễn giải chúng là các cửa sổ có cùng độ dài ngày.

Bảng 1.2. 1.2. Quy trình CRISP-DM và tiêu chí thành công

Nhóm,Mục tiêu trước test,Cách kiểm tra

Phân lớp,"ROC-AUC test ≥0,65",Tập test giữ riêng

Giá trị dự đoán,"AUC tăng ≥0,05 so baseline",Baseline hằng lớp phổ biến

Luật,Ít nhất 5 luật được đánh giá,"Lift, Kulczynski, IR"

Phân cụm,Silhouette >0,Cùng tập và biểu diễn

Gợi ý,Recall@10 vượt phổ biến,Cùng ứng viên và loại phim đã biết



## Chương 2. Hiểu dữ liệu — nguồn và thang đo

MovieLens 1M do GroupLens phát hành [3], [8]. Ba bảng ratings.dat, users.dat và movies.dat liên kết qua UserID/MovieID. Dữ liệu được ưu tiên tải từ nguồn; khi nguồn lỗi chứng chỉ, dùng bản sao cố định theo commit nhưng bắt buộc khớp SHA-256 bản ZIP gốc trong danh mục TensorFlow Datasets.

Manifest giữ URL tải thực tế và hash từng tệp. Không đổi tên tuổi thành tuổi chính xác hoặc coi nghề nghiệp, ID và mã vùng là biến liên tục. Thể loại là đa nhãn; tách thể loại chỉ trong các góc nhìn phù hợp, không nhân bản bảng đánh giá chính.

Bảng 2.1. Chương 2. Hiểu dữ liệu — nguồn và thang đo

Bảng,Thuộc tính,Lưu trữ,Thang đo

ratings,user_id,integer,Định danh

ratings,movie_id,integer,Định danh

ratings,rating,integer 1–5,Thứ bậc

ratings,timestamp,integer,Khoảng

users,user_id,integer,Định danh

users,gender,string,Định danh

users,age,integer code,Thứ bậc

users,occupation,integer code 0–20,Định danh

users,zip_code,string,Định danh

movies,movie_id,integer,Định danh

movies,title,string,Định danh

movies,genres,pipe-separated string,Định danh đa nhãn



## 2.2. Báo cáo sức khỏe dữ liệu gốc

Audit ghi nhận 0 ô thiếu sau phân tích cú pháp, 0 cặp người dùng–phim trùng và không có lỗi khóa tham chiếu. Kiểm tra số dòng sau ghép đảm bảo mỗi đánh giá vẫn là một quan sát.

Có 15 mã vùng không theo mẫu ZIP Mỹ. Đây là cảnh báo định dạng, chưa đủ căn cứ kết luận sai. Dữ liệu nhân khẩu tự khai không được kiểm chứng; không xóa các dòng này và không suy đoán vị trí địa lý từ mã bất thường.

Các kiểm tra bao gồm miền điểm 1–5, mã tuổi/nghề/giới, timestamp, tên phim, thể loại, thiếu và trùng. Báo cáo này không khẳng định không còn mọi lỗi ngữ nghĩa; các tên phim nhập thủ công vẫn có thể có khác biệt cách viết.

Bảng 2.2. 2.2. Báo cáo sức khỏe dữ liệu gốc

Kiểm tra,Số trường hợp,Mức

ratings.missing_cells,0,error

users.missing_cells,0,error

movies.missing_cells,0,error

users.duplicate_primary_key,0,error

movies.duplicate_primary_key,0,error

ratings.duplicate_user_movie_pair,0,error

ratings.orphan_user,0,error

ratings.orphan_movie,0,error

users.invalid_age_code,0,error

users.non_us_zip_pattern,15,warning



## 2.3. Phân bố đánh giá và cách hiểu nhãn thích

Có 575,281 đánh giá từ 4 sao, tương đương 57.52% số đánh giá quan sát. Điểm trung bình là 3.582, trung vị 4; điểm sao có thứ bậc nên cần đọc trung bình cùng phân bố.

Nhãn thích được xác định từ điểm gốc, không từ điểm đã chuẩn hóa. Điểm 1–3 được gộp thành nhãn không thích theo định nghĩa của đề tài; điều này không có nghĩa mọi người chấm 3 sao đều ghét phim. Những cặp không có đánh giá vẫn chưa biết.

Phân bố toàn bộ chỉ phục vụ khám phá D2. Tỷ lệ lớp của từng tập được báo cáo riêng sau khi chia; không đưa tỷ lệ toàn bộ vào đặc trưng hoặc giả định lớp test có tỷ lệ giống train.

![Hình 2.1. Phân bố điểm; mẫu số là các đánh giá quan sát được.](figures/01_rating_distribution.png)

## 2.4. Mức hoạt động người dùng và độ phổ biến phim

Mỗi người dùng có từ 20 đến 2,314 đánh giá trong bộ gốc. Danh mục có 177 phim chưa được đánh giá; thống kê lượt/phim giữ các phim này với số lượt bằng 0.

Mật độ đánh giá quan sát trên toàn danh mục là 4.265%. Tính thưa và mức hoạt động khác nhau là lý do cần báo cáo độ bao phủ, xử lý người dùng mới và tránh chỉ dựa vào confidence của phim phổ biến. Các phân bố không chứng minh quan hệ nhân quả.

![Hình 2.2. Số đánh giá mỗi người dùng.](figures/02_user_activity.png)

![Hình 2.3. Số đánh giá mỗi phim trong danh mục, gồm phim chưa được đánh giá.](figures/03_movie_activity.png)

## 2.5. Sở thích theo thể loại và nhóm tuổi

Mỗi ô heatmap là tỷ lệ điểm ≥4 trong các đánh giá của thể loại–nhóm tuổi tương ứng. Nhóm tuổi lấy từ mã nguồn; số mẫu mỗi ô được lưu trong genre_age_statistics.csv để tránh diễn giải tỷ lệ cao từ nhóm rất nhỏ.

Một phim đa thể loại đóng góp đánh giá cho từng thể loại của nó trong góc nhìn này. Vì vậy tổng số mẫu qua các thể loại vượt số đánh giá; không cộng các ô để suy ra tổng người dùng hay tổng đánh giá.

Khác biệt quan sát có thể chịu ảnh hưởng cách chọn phim và mức hoạt động. Heatmap mô tả mẫu MovieLens lịch sử, không đại diện tất cả khán giả và không xác định sở thích của một cá nhân chỉ từ tuổi.

![Hình 2.4. Tỷ lệ thích (%) theo thể loại và mã nhóm tuổi; số mẫu nằm trong bảng CSV đi kèm.](figures/05_genre_age_heatmap.png)

## Chương 3. Chuẩn bị dữ liệu — tích hợp và kiểm soát chất lượng

Ghép ratings với users và movies bằng quan hệ nhiều–một, giữ 1,000,209 đánh giá. Không loại dòng và không điền giá trị thiếu vào dữ liệu gốc. Bảng tích hợp lưu nhãn liked, nhóm tuổi và năm phát hành; các tệp gốc giữ nguyên hash.

Các kiểm tra dư thừa được thực hiện trên thống kê người dùng train. Tương quan Spearman giữa số lượt, điểm trung bình, độ lệch chuẩn và tỷ lệ thích giúp nhận diện thông tin gần nhau. Kiểm định χ² giới–nghề dùng một dòng/người dùng hoạt động, không nhân trọng số theo số đánh giá.

χ²=440.90, df=20; Cramér V=0.301; 1 ô có tần số kỳ vọng dưới 5. Đây là kiểm tra mô tả quan hệ, không phải căn cứ tự động loại thuộc tính hay khẳng định nhân quả.

Bảng 3.1. Chương 3. Chuẩn bị dữ liệu — tích hợp và kiểm soát chất lượng

Kiểm soát,Kết quả

Đánh giá trước/sau ghép,"1,000,209 / 1,000,209"

Dòng bị loại,0

Ô gốc được điền,0

Mã vùng cảnh báo giữ lại,15

Nguồn kiểm tra tương quan,train_user_stat_correlations.csv



## 3.2. Chia theo thời gian và ranh giới thông tin

Sắp xếp theo timestamp, dùng mốc gần 70% và 85% để chia toàn cục. Mọi bản ghi cùng timestamp đi cùng phía của mốc. Tỷ lệ thực tế có thể lệch nhẹ mục tiêu; số dòng và thời điểm cực trị được lưu trong split_summary.csv.

Trong train, đặc trưng của một hàng chỉ dùng các nhóm timestamp nhỏ hơn thời điểm của hàng đó. Các đánh giá cùng lúc không nhìn thấy nhau. Trong validation và test, đóng băng thống kê từ train, không cập nhật bằng nhãn của các hàng đánh giá.

Mã hóa và chuẩn hóa được fit lại trong từng fold huấn luyện. Đặc trưng người dùng/phim mới có cờ nhận diện và prior cố định: điểm 3,5, tỷ lệ thích 0,5, số lượt 0. Các giá trị này được định nghĩa trước, không tính từ test.

Bảng 3.2. 3.2. Chia theo thời gian và ranh giới thông tin

Tập,Đánh giá,Tỷ lệ (%),Người dùng,Phim

train,700148,70.0002,4870,3633

validation,150029,14.9998,1352,3426

test,150032,15.0001,1512,3482



## 3.3. Chuẩn hóa điểm và thí nghiệm thiếu có kiểm soát

Điểm chuẩn hóa theo người dùng: z=(rating−mean_user)/std_user. Thống kê lấy từ train; độ lệch chuẩn thiếu hoặc bằng 0 được thay mẫu số 1. Giữ điểm gốc để tạo nhãn và giỏ phim thích; cột z phục vụ phân tích riêng, không thay đổi định nghĩa thích.

Do dữ liệu gốc không có thiếu, dự án thực hiện một thí nghiệm riêng: che ngẫu nhiên 5% điểm trong train, cố định seed 42, so sánh điền bằng trung bình toàn cục với trung bình người dùng có fallback. Mỗi phương pháp chỉ tính thống kê trên phần không bị che.

Đây là mô phỏng, không phải báo cáo dữ liệu gốc có thiếu. MAE đo khả năng khôi phục phần che; nhóm vẫn cần xác nhận với giảng viên việc thí nghiệm này có đáp ứng yêu cầu so sánh xử lý thiếu của học phần hay không.

Bảng 3.3. 3.3. Chuẩn hóa điểm và thí nghiệm thiếu có kiểm soát

Phương pháp,MAE,Điểm che trong train

global_mean,0.9312,35007

user_mean_with_global_fallback,0.8268,35007



## 3.4. Ma trận thưa và giảm chiều SVD

Ma trận train có kích thước 4870×3633, gồm 407,879 tương tác tích cực. Giá trị 1 biểu thị đã chấm từ 4 sao; ô 0 là chưa quan sát tương tác tích cực, không được diễn giải thành nhãn không thích.

TruncatedSVD được fit trên train với seed 42. 64 thành phần giữ 37.33% phương sai. Các mức 8/16/32/64 là tổng tích lũy theo cùng một phép phân rã 64 chiều, không phải bốn lần tối ưu độc lập.

SVD phục vụ đánh giá giảm chiều và biểu diễn người dùng [5]. Mô hình phân lớp hiện dùng đặc trưng lịch sử cùng metadata để giữ cách giải thích rõ; không tuyên bố SVD đã cải thiện phân lớp khi chưa thực nghiệm so sánh điều đó.

![Hình 3.1. Thông tin giữ lại khi giảm chiều ma trận thích trong train.](figures/08_svd_variance.png)

## Chương 4. Khai phá luật — giao dịch và Apriori

Tập giao dịch gồm 4,870 người dùng có đánh giá trong train, kể cả 24 giỏ rỗng sau lọc. Mỗi giỏ là tập phim được chấm ≥4, không lặp mục. Mẫu số support luôn là toàn bộ người dùng train.

Để kiểm soát chi phí, giới hạn 120 phim có nhiều lượt thích nhất trong train và độ dài tập mục 3. Giữ 115,927/407,879 tương tác tích cực. Giới hạn này làm giảm khả năng gợi ý phim đuôi dài và phải nêu khi đánh giá.

Apriori dùng tính chất mọi tập con của tập phổ biến đều phổ biến để tỉa ứng viên [4]. Danh sách người dùng của từng tập được lưu bằng bitset; phép giao và đếm bit là cách tính support, vẫn sinh và tỉa theo Apriori. Kết quả được đối chiếu thư viện trên cùng dữ liệu và mẫu số.

Bảng 4.1. Chương 4. Khai phá luật — giao dịch và Apriori

Độ dài,Ứng viên,Phổ biến,Thời gian (s)

1,120,120,0.0423

2,7140,1611,0.0143

3,15101,2135,0.0669



## 4.2. Khảo sát và chọn ngưỡng bằng validation

Khảo sát support 0,04/0,06/0,08, confidence 0,45/0,60, lift tối thiểu 1,05. Chọn support=0.08, confidence=0.6 bằng Recall@10 validation; nếu hòa, ưu tiên precision rồi ít luật hơn. Test chưa được đọc khi lựa chọn.

Cấu hình chọn có 3,866 tập mục và 4,012 luật. Mọi tập mục và số đếm khớp mlxtend FP-growth trên toàn bộ giao dịch đã lọc; kiểm thử nhỏ còn đối chiếu trực tiếp mlxtend Apriori.

Đường số luật giúp giải thích tác động của ngưỡng; thời gian trong CSV là thời gian khai phá, không gồm toàn bộ đánh giá gợi ý. Không suy ra thuật toán nhanh hơn mọi thư viện từ một lần chạy trên máy này.

![Hình 4.1. Ảnh hưởng của ngưỡng và Recall@10 validation; lựa chọn không dựa vào test.](figures/09_rule_threshold_survey.png)

## 4.3. Độ đo chất lượng và độ phổ biến

Với a là số giỏ chứa A, b chứa B, c chứa cả A và B, N là số giỏ: support=c/N; confidence=c/a; lift=(c/a)/(b/N); Kulczynski=0,5×(c/a+c/b); IR=|a−b|/(a+b−c). Các số đếm được kiểm tra hợp lệ trước phép chia.

Confidence cao có thể xuất hiện khi B vốn rất phổ biến. Lift so với nền độc lập, Kulczynski xem hai chiều và IR chỉ ra chênh lệch tần suất hai phía. Báo cáo xem chúng cùng số đếm, không coi một ngưỡng đơn lẻ là bằng chứng nhân quả.

Tập luật vẫn có thiên lệch do người dùng tự chọn phim để đánh giá và do giới hạn 120 phim. Các luật nhiều phim ở vế trái vẫn dùng để gợi ý, nhưng không được tùy tiện chuyển thành nhiều cạnh đôi trong đồ thị.

![Hình 4.2. Support–confidence và lift của các luật đạt ngưỡng.](figures/10_rule_quality.png)

## 4.4. Năm luật tiêu biểu và cơ chế giải thích

Luật 1: Terminator, The (1984) + Lethal Weapon (1987) → Die Hard (1988). Trong 500 giỏ có đủ vế trái, 402 giỏ cũng chứa phim vế phải: confidence=80.4%. Support=0.083; lift=3.995; Kulczynski=0.607; IR=0.445. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp 4.00 lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.

Luật 2: Raiders of the Lost Ark (1981) + Lethal Weapon (1987) → Indiana Jones and the Last Crusade (1989). Trong 593 giỏ có đủ vế trái, 426 giỏ cũng chứa phim vế phải: confidence=71.8%. Support=0.087; lift=3.706; Kulczynski=0.585; IR=0.316. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp 3.71 lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.

Luật 3: Taxi Driver (1976) + Godfather, The (1972) → Godfather: Part II, The (1974). Trong 526 giỏ có đủ vế trái, 407 giỏ cũng chứa phim vế phải: confidence=77.4%. Support=0.084; lift=3.496; Kulczynski=0.576; IR=0.461. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp 3.50 lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.

Luật 4: Jurassic Park (1993) + Alien (1979) → Aliens (1986). Trong 534 giỏ có đủ vế trái, 402 giỏ cũng chứa phim vế phải: confidence=75.3%. Support=0.083; lift=3.478; Kulczynski=0.567; IR=0.438. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp 3.48 lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.

Luật 5: Indiana Jones and the Last Crusade (1989) → Raiders of the Lost Ark (1981) + Star Wars: Episode VI - Return of the Jedi (1983). Trong 944 giỏ có đủ vế trái, 625 giỏ cũng chứa phim vế phải: confidence=66.2%. Support=0.128; lift=3.463; Kulczynski=0.667; IR=0.010. Tỷ lệ thích vế phải trong nhóm khớp luật cao gấp 3.46 lần tỷ lệ nền. Chỉ đưa phim này vào ứng viên khi người dùng chưa đánh giá phim đó.

Các luật có vế phải khác nhau và minh họa quan hệ trong tập train. Confidence là tỷ lệ quan sát của nhóm giao dịch, chưa phải xác suất đã hiệu chỉnh cho một cá nhân. IR cho biết chênh lệch độ phổ biến giữa hai vế; cần đọc cùng lift và Kulczynski.

## 4.5. Từ luật kết hợp đến danh sách gợi ý

Gọi H là tập phim người dùng đã thích và V là toàn bộ phim đã đánh giá. Luật A→B được kích hoạt khi A là tập con của H. Chỉ giữ phim thuộc B nhưng không thuộc V và có trong danh mục ứng viên; khi lọc thể loại, phim còn phải thỏa bộ lọc đó.

Hàm xếp hạng trong mã nguồn: score(A→B) = confidence × log₂(max(lift, 1)) × √support. Đây là quy tắc kết hợp được dự án ấn định cho thực nghiệm, không phải một công thức tối ưu đã được chứng minh. Nếu nhiều luật cùng gợi ý một phim, lấy điểm lớn nhất và giữ luật đó làm lời giải thích; hòa điểm được sắp theo MovieID.

Lấy tối đa K phim có điểm cao nhất. Nếu chưa đủ K, bổ sung từ danh sách phim phổ biến của train, tiếp tục loại phim đã đánh giá và phim trùng. Cơ chế này tạo một danh sách kết hợp luật và fallback, vì vậy số lượng luật lớn không đồng nghĩa mọi vị trí trong Top-K đều do luật tạo ra.

Trong lần đánh giá test, 49.06% vị trí thực trả về có nguồn từ luật; phần còn lại từ fallback. Độ bao phủ danh mục của cả hai phương pháp là 3.33%. Giới hạn 120 phim ở bước khai phá khiến kết quả tập trung vào phim quen thuộc; đây là một giới hạn của thiết kế, chưa phải bằng chứng về nguyên nhân duy nhất khiến Recall@10 không cải thiện.

Ví dụ thao tác: chọn các phim ở vế trái của một luật trong mục 4.4, kiểm tra phim vế phải xuất hiện trong tập ứng viên và mở phần giải thích. Thứ hạng thực tế còn phụ thuộc các luật khác, phim đã đánh giá, bộ lọc và K; ví dụ này là hướng dẫn kiểm tra, không gán một thứ hạng chưa được đo.

## Chương 5. Phân lớp — phương pháp và thiết kế thực nghiệm

Đơn vị mẫu là một đánh giá quan sát; nhãn 1 nếu điểm ≥4, ngược lại 0. Bernoulli Naïve Bayes viết từ đầu dùng đặc trưng nhị phân; logistic dùng cùng nhóm thông tin với đặc trưng số chuẩn hóa. Baseline luôn dự đoán lớp phổ biến trong train.

Thông tin gồm metadata người dùng/phim và lịch sử: số lượt, điểm trung bình, tỷ lệ thích, độ lệch chuẩn của người dùng/phim, năm phát hành và cờ chưa có lịch sử. Các lịch sử train loại trừ hàng hiện tại và mọi hàng cùng timestamp.

Chọn tham số bằng 3 fold thời gian trên train, theo AUC trung bình. Naïve Bayes tự cài và thư viện chênh xác suất tối đa 7.44e-15 trên validation. Đây là đối chiếu tính đúng cài đặt, không phải bằng chứng đáp ứng yêu cầu nhóm tự viết khi có hỗ trợ AI.

Bảng 5.1. Chương 5. Phân lớp — phương pháp và thiết kế thực nghiệm

Mô hình,Tham số,AUC CV,F1 CV

bernoulli_nb,0.5000,0.6969,0.6762

bernoulli_nb,1.0000,0.6969,0.6762

logistic,0.3000,0.7265,0.7056

logistic,1.0000,0.7265,0.7054



## 5.2. Kết quả phân lớp trên test giữ riêng

Logistic được chọn bằng CV; ngưỡng 0.35 được chốt bằng F1 validation. Trên 150,032 dòng test, precision=0.6349, recall=0.9096, F1=0.7478, ROC-AUC=0.7306.

Bảng báo cáo các mô hình đã chốt, không dùng bảng này để chọn lại tham số. Ngưỡng thiên về recall làm tăng số gợi ý tích cực sai; tùy chi phí nghiệp vụ, thay đổi ngưỡng phải được kiểm tra trên một tập đánh giá mới.

Bảng 5.2. 5.2. Kết quả phân lớp trên test giữ riêng

Mô hình,Ngưỡng,Precision,Recall,F1,AUC

logistic,0.3500,0.6349,0.9096,0.7478,0.7306

bernoulli_nb,0.2500,0.6653,0.7704,0.7140,0.7072

baseline,0.5000,0.5542,1.0000,0.7132,0.5000



![Hình 5.1. Ma trận nhầm lẫn; trục thực tế và dự đoán được ghi rõ.](figures/15_confusion_matrix.png)

## 5.3. ROC, PR và ý nghĩa của mô hình cơ sở

ROC đánh giá khả năng xếp hạng qua các ngưỡng; PR thể hiện đánh đổi precision–recall cho lớp thích. Average precision trong CSV đi cùng PR; không thay thế bằng accuracy khi đánh giá nhãn có tỷ lệ khác nhau.

Baseline lớp phổ biến có thể có F1 tương đối cao dù không xếp hạng được các mẫu: AUC của điểm hằng là 0,5. Vì vậy phải xem nhiều độ đo, cùng định nghĩa lớp dương và cùng tập dữ liệu, thay vì kết luận chỉ từ một chỉ số.

Dữ liệu chỉ có nhãn ở những phim người dùng đã chọn đánh giá. Kết quả này chưa đo khả năng dự đoán mọi phim chưa xem; cũng chưa kiểm tra hiệu quả của một hệ thống gợi ý trực tuyến.

![Hình 5.2. ROC và PR của các mô hình trên cùng tập test.](figures/16_roc_pr.png)

## 5.4. Phân tích lỗi và giải thích đặc trưng

Nhóm người dùng mới có 74,005 đánh giá, F1=0.7574; nhóm cặp người dùng/phim đã biết có 75,930 đánh giá, F1=0.7386. F1 nhóm người dùng mới cao hơn trong lần đo này không chứng minh cold-start dễ hơn: tỷ lệ lớp và độ khó các nhóm có thể khác nhau.

Ví dụ false positive: người dùng 326, phim 1193, điểm gốc 3, mô hình cho điểm dự đoán thích 0.7408; với ngưỡng 0.35, hàng này bị dự đoán là thích. Toàn bộ test có 43,491 false positive và 7,517 false negative.

Hệ số logistic phản ánh mô hình trong biểu diễn hiện tại, không phải tác động nhân quả của một thuộc tính. Các đặc trưng lịch sử có thể tương quan; dấu và độ lớn hệ số cần đọc cùng chuẩn hóa và mã hóa.

Ví dụ sai được lưu trong classification_error_examples.csv, kèm nhãn, dự đoán và điểm. Sau khi xem test, các phát hiện lỗi chỉ phục vụ giới hạn/hướng phát triển; không chỉnh ngưỡng rồi báo lại cùng test như một kết quả độc lập.

Bảng 5.3. 5.4. Phân tích lỗi và giải thích đặc trưng

Nhóm,Số mẫu,F1,Tỷ lệ lỗi

known_user_and_movie,75930,0.7386,0.3529

new_movie,97,0.6721,0.4124

new_user,74005,0.7574,0.3266



![Hình 5.3. Các hệ số có trị tuyệt đối lớn trong logistic.](figures/18_logistic_coefficients.png)

## 5.5. Nguyên lý mô hình và ý nghĩa đánh giá

Bernoulli Naïve Bayes giả định các đặc trưng nhị phân độc lập có điều kiện theo lớp [5]. Với n_c mẫu lớp c và n_jc mẫu có đặc trưng j bằng 1, ước lượng có làm trơn là θ_jc=(n_jc+α)/(n_c+2α). Prior lớp lấy từ tần suất lớp của phần huấn luyện.

Điểm log của lớp: log P(c) + tổng theo j của [x_j log θ_jc + (1−x_j) log(1−θ_jc)]. Tính cả sự có mặt và vắng mặt của đặc trưng. Mã dùng logsumexp để chuẩn hóa các điểm thành xác suất mà giảm rủi ro tràn/thiếu số; alpha phải dương và đầu vào được kiểm tra chỉ chứa 0/1.

Logistic Regression dùng p(y=1|x)=1/(1+exp(−(wᵀx+b))) với regularization L2 và C=1. Mô hình này thuộc họ tuyến tính phân biệt, khác họ xác suất sinh của Naïve Bayes. Dữ liệu số được chuẩn hóa và biến định danh được mã hóa trên train; các ngưỡng tạo đặc trưng nhị phân của NB cũng được học trong phần train tương ứng.

Precision=TP/(TP+FP), recall=TP/(TP+FN), F1=2×precision×recall/(precision+recall). ROC-AUC đánh giá thứ hạng qua các ngưỡng; F1 phụ thuộc ngưỡng đã chọn. Các công thức và API đánh giá được đối chiếu tài liệu scikit-learn [5].

Ngưỡng logistic 0.35 cho recall 90.96% nhưng precision chỉ 63.49%. Kết quả phù hợp một bản thử nghiệm ưu tiên thu hồi nhiều đánh giá tích cực; muốn giảm gợi ý sai cần chốt chi phí lỗi và thiết kế đánh giá mới, thay vì tự sửa ngưỡng sau khi đọc test.

## Chương 6. Phân cụm — biểu diễn và chọn số cụm

Hồ sơ người dùng được tính từ các phim đã thích trong train. Mỗi phim phân bổ trọng số đều cho các thể loại của nó; vector sau cùng có tổng bằng 1. Chỉ phân cụm người có ít nhất 5 phim thích, báo cáo riêng người chưa đủ lịch sử.

Có 4,807 người dùng đủ điều kiện; loại khỏi phân cụm 63 người dùng train chưa đủ 5 phim thích. StandardScaler được fit trên chính các hồ sơ train này.

So sánh K-means và phân cấp Ward ở k=2…6, cùng dữ liệu và mẫu silhouette cố định tối đa 1500 người. Chọn kmeans, k=2 theo silhouette cao nhất; elbow giúp xem mức giảm inertia, không coi điểm khuỷu là quy tắc tuyệt đối.

![Hình 6.1. Elbow và silhouette trên cùng tập hồ sơ người dùng train.](figures/11_cluster_selection.png)

## 6.2. Chân dung các nhóm khán giả

Cụm 0 có 1.648 người dùng, nổi bật Action / Drama / Comedy; cụm 1 có 3.159 người dùng, nổi bật Drama / Comedy / Thriller. Tỷ trọng thể loại cao nhất tương ứng là 16,86% và 28,91%. Tên cụm lấy từ hai thể loại đứng đầu, là nhãn mô tả trung bình và không đồng nghĩa mọi thành viên đều chỉ thích các thể loại đó.

Với cụm thiên Action / Drama, có thể thử một bộ sưu tập phim hành động gắn với luật đồng sở thích; với cụm Drama / Comedy, có thể thử bộ lọc thiên nội dung tâm lý/hài. Đây là đề xuất thử nghiệm từ chân dung, chưa phải kết quả đo hiệu quả chiến dịch.

Silhouette 0.1550 cho thấy sự phân tách có giới hạn. Có thể dùng chân dung để thiết kế bộ lọc nội dung thử nghiệm, nhưng chưa đủ để chia chiến dịch cứng hoặc suy đoán đặc điểm cá nhân ngoài dữ liệu.

Bảng quy mô và tỷ trọng giúp tránh đọc màu heatmap mà bỏ qua số người. Dashboard có thể lọc tuổi/cụm để xem lại phạm vi; người dùng thiếu lịch sử không bị gán một nhãn cụm giả.

Bảng 6.1. 6.2. Chân dung các nhóm khán giả

Cụm,Người dùng,Nhãn mô tả,Tỷ trọng thể loại đầu

0,1648,Action / Drama,0.1686

1,3159,Drama / Comedy,0.2891



![Hình 6.2. Tỷ trọng thể loại trung bình trong từng cụm (%).](figures/12_cluster_portraits.png)

## 6.3. Trực quan hóa cụm và giới hạn phép chiếu

PCA hai chiều chỉ dùng để minh họa vị trí các hồ sơ sau chuẩn hóa. Thuật toán phân cụm và silhouette được tính trên toàn bộ không gian đặc trưng thể loại, không tính lại trên hai tọa độ hiển thị.

Điểm chồng lấp trong hình không đủ kết luận phân cụm sai; ngược lại, hai đám tách biệt trên một hình cũng không chứng minh kết quả hữu ích. Cần kết hợp silhouette, quy mô, hồ sơ thể loại và câu hỏi nghiệp vụ.

Hướng phát triển gồm kiểm tra độ ổn định theo seed và giai đoạn thời gian, thử thêm thuật toán cho hình dạng khác. Những hướng đó chưa được thực nghiệm trong bản hiện tại nên không được trình bày như kết quả đã đạt.

![Hình 6.3. Phép chiếu PCA phục vụ minh họa; không phải không gian dùng tính silhouette.](figures/13_cluster_projection.png)

## 6.4. Đồ thị phim và phim trung tâm

Mỗi nút là phim, cạnh có hướng A→B khi có luật đơn A→B đạt ngưỡng; trọng số là lift. Mạng đầy đủ có 109 nút và 363 cạnh. Luật có nhiều phim ở vế trái vẫn tồn tại trong hệ gợi ý, nhưng không được chuyển sai thành cạnh đôi.

Tính bậc vào/ra và PageRank có trọng số trên mạng đầy đủ. Hình chỉ hiển thị tối đa 35 phim và 100 cạnh để đọc được; độ trung tâm không được tính lại trên mạng con rồi báo như kết quả đầy đủ.

Ba phim đứng đầu PageRank là The Empire Strikes Back (0,2345), A New Hope (0,2063) và Raiders of the Lost Ark (0,1607). Hai phim Star Wars đứng đầu gợi ý một cấu trúc liên kết tập trung quanh các phim cùng thương hiệu trong bộ luật này; cần đọc cùng tần suất và ngưỡng lọc.

PageRank cao mô tả vị trí liên kết trong mạng đã xây dựng, không đo chất lượng hay doanh thu phim. Giới hạn top 120 phim và các ngưỡng ảnh hưởng trực tiếp đến cấu trúc mạng.

Bảng 6.2. 6.4. Đồ thị phim và phim trung tâm

ID,Phim,PageRank

1196,Star Wars: Episode V - The Empire Strikes Back (1980),0.2345

260,Star Wars: Episode IV - A New Hope (1977),0.2063

1198,Raiders of the Lost Ark (1981),0.1607

1210,Star Wars: Episode VI - Return of the Jedi (1983),0.0738

2858,American Beauty (1999),0.0340



![Hình 6.4. Mạng con hiển thị; nhãn là MovieID, tên đầy đủ trong bảng centrality.](figures/14_movie_network.png)

## Chương 7. Triển khai — dashboard và thao tác demo

Dashboard CineScope có 5 KPI, bộ lọc tuổi/cụm/thể loại, danh sách Top-K có giải thích, chân dung cụm và mạng phim. Một màn hình chính phục vụ khám phá; tab kiểm chứng chứa kết quả mô hình và tiêu chí thành công.

KPI phụ thuộc bộ lọc nhóm và lịch sử train; số luật toàn mô hình được ghi nhãn riêng. Người dùng được chọn chỉ quyết định danh sách gợi ý. Chế độ chọn phim thủ công dùng những phim đó làm lịch sử thích, không giả định biết các phim khác đã xem.

Ảnh dưới được chụp từ dashboard chạy thực tế bằng Edge headless; kiểm thử thay nhóm tuổi, thể loại và chế độ gợi ý không phát sinh lỗi ứng dụng.

![Hình 7.1. Màn hình thực tế của dashboard tại độ phân giải 1600×1050.](../demo/01_dashboard_overview.png)

## 7.2. Đánh giá danh sách gợi ý theo thời gian

Phần mở rộng dùng lịch sử train để gợi ý và kiểm tra các phim được chấm ≥4 trong test, chưa có trong lịch sử đầu vào và thuộc danh mục train. Mọi phương pháp dùng cùng tập ứng viên; loại tất cả phim đã đánh giá, kể cả chấm thấp.

Có 1,486 người dùng đủ điều kiện, 26 người không có phim liên quan đủ điều kiện, 561 người dùng chưa có lịch sử train và 61 tương tác tích cực ngoài danh mục train. Precision@10 chia cho 10; Recall@10 chia cho số phim liên quan của từng người, sau đó lấy trung bình người dùng.

Luật đạt Recall@10=0.05143; phổ biến đạt 0.05187. Mục tiêu vượt baseline chưa đạt. 49.1% vị trí gợi ý đến từ luật, phần còn lại từ fallback. Không chỉnh lại cấu hình bằng test; relevance chưa quan sát vẫn là chưa biết.

![Hình 7.2. So sánh luật và phổ biến trên cùng ứng viên và tập người dùng đủ điều kiện.](figures/17_recommendation_comparison.png)

## 7.3. Đối chiếu mục tiêu, khuyến nghị và hạn chế

Đối chiếu mục tiêu phải giữ cả dòng chưa đạt. Các kết quả được tái lập bằng script và kiểm tra checksum; điều đó không tự chứng minh tác động kinh doanh hay mức độ đáp ứng yêu cầu tự lập trình của sinh viên.

Nhóm vận hành nội dung có thể dùng luật để giải thích đề xuất; đội phân tích cần duy trì baseline phổ biến, báo cáo độ bao phủ và thu thập một đợt đánh giá độc lập trước thử nghiệm cải tiến. Chưa có căn cứ cam kết tăng tỷ lệ xem hoặc giữ chân người dùng.

Hạn chế chính: dữ liệu lịch sử tự chọn đánh giá, metadata tự khai, cold-start, 120 phim trong khai phá luật, nhãn nhị phân hóa điểm, phân cụm tách chưa rõ và chưa có đánh giá trực tuyến. Quyết định cải tiến cần một tập đánh giá mới, không khai thác lại test hiện tại.

Bảng 7.1. 7.3. Đối chiếu mục tiêu, khuyến nghị và hạn chế

Tiêu chí,Mục tiêu,Kết quả,Đánh giá

Test ROC-AUC >= target,0.6500,0.7306,Đạt

ROC-AUC gain over baseline,0.0500,0.2306,Đạt

At least 5 association rules,5.0000,4012.0000,Đạt

Positive cluster silhouette,0.0000,0.1550,Đạt

Recall@10 exceeds popularity baseline,0.0000,-0.0004,Chưa đạt



## Chương 8. Kết luận và hướng phát triển

Bản kỹ thuật đã triển khai quy trình từ dữ liệu gốc đến phân tích, mô hình, dashboard và tài liệu. Các phương pháp được nối với câu hỏi nghiệp vụ; raw files giữ nguyên, phép ghép không nhân dòng và thống kê được truy vết theo cấu hình.

Các kết quả chính gồm 4,012 luật được đánh giá, logistic AUC=0.7306, F1=0.7478, 2 cụm khán giả và đồ thị 109 phim. Gợi ý bằng luật chưa vượt baseline theo Recall@10; giá trị hiện tại nằm ở khả năng giải thích cùng cơ chế dự phòng.

Hướng phát triển là đánh giá ổn định phân cụm, mở rộng phim đuôi dài, kết hợp nội dung hoặc tín hiệu cộng tác, hiệu chỉnh điểm mô hình và thu thập dữ liệu đánh giá mới. Mỗi cải tiến cần thiết kế thực nghiệm mới, kèm baseline và báo cáo phạm vi áp dụng.

Trước khi nộp, nhóm cần tự kiểm chứng và hoàn thiện diễn giải, phần tự lập trình theo mục 3.5, thông tin thành viên, phân công và chữ ký. Báo cáo này công khai việc hỗ trợ AI, không được xem là chứng nhận nhóm đã tự thực hiện mọi phần.

## TÀI LIỆU THAM KHẢO

[1] S. Russell, P. Norvig, Artificial Intelligence: A Modern Approach, Pearson, 2022. Theo danh mục tài liệu học phần.

[2] Lê Văn Phùng, Quách Xuân Trưởng, Khai phá dữ liệu, NXB Thông tin và Truyền thông, 2017. Theo danh mục học phần.

[3] F. M. Harper and J. A. Konstan, “The MovieLens Datasets: History and Context,” ACM TiiS, vol. 5, no. 4, article 19, 2015. doi:10.1145/2827872.

[4] R. Agrawal and R. Srikant, “Fast Algorithms for Mining Association Rules,” Proc. 20th VLDB, 1994, pp. 487–499. https://www.vldb.org/conf/1994/P487.PDF.

[5] scikit-learn developers, scikit-learn 1.6.1 documentation: https://scikit-learn.org/1.6/; Bernoulli NB: https://scikit-learn.org/1.6/modules/naive_bayes.html#bernoulli-naive-bayes. Truy cập 08/12/2026.

[6] mlxtend documentation: https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/apriori/ — frequent itemsets reference.

[7] Streamlit documentation: https://docs.streamlit.io/ — dashboard and AppTest.

[8] GroupLens, MovieLens 1M: https://grouplens.org/datasets/movielens/1m/ — dữ liệu, schema và điều kiện sử dụng.

[9] TensorFlow Datasets, movielens checksum registry: https://github.com/tensorflow/datasets/blob/master/tensorflow_datasets/url_checksums/movielens.txt.

[10] Khoa Công nghệ thông tin, Trường Đại học Điện lực, Hướng dẫn thi báo cáo chuyên đề và danh mục đề tài, học phần 004759, học kỳ I, năm học 2026–2027. Tài liệu yêu cầu do người dùng cung cấp.

Mã nguồn tham khảo thuật toán: nguyên lý trong [4], đối chiếu API [5]–[6]. Các module viết từ đầu trong dự án có hỗ trợ AI; xem phụ lục khai báo.

## PHỤ LỤC A. Chạy lại và cấu hình thực nghiệm

Tạo môi trường Python 3.12, cài requirements.txt. Trong dự án hiện tại, dùng trực tiếp .venv/Scripts/python.exe. Tải dữ liệu bằng scripts/download_data.py; script kiểm tra SHA-256 trước giải nén và giữ nguyên dữ liệu gốc.

Chạy scripts/run_pipeline.py để lần lượt chuẩn bị, phân lớp, luật, phân cụm/đồ thị và đánh giá cuối. Có thể chạy --stage prepare/classify/rules/cluster/evaluate. Tạo báo cáo bằng scripts/build_publication.py, node scripts/render_documents.mjs --report-only, node scripts/export_report_pdf.mjs rồi scripts/finalize_docx.py và scripts/inspect_publication.py; thư viện Node.js cài bằng npm ci --ignore-scripts.

Mở dashboard bằng python -m streamlit run app/dashboard.py. scripts/capture_demo.mjs chụp ảnh thực bằng Edge; hướng dẫn chi tiết và phiên bản thư viện nằm trong README, requirements.txt và package-lock.json.

Đổi support để minh họa bằng --stage rules --support 0.1; đổi số cụm bằng --stage cluster --clusters 3. Các kết quả demo được ghi riêng, không thay thế artifacts chốt phục vụ đánh giá và báo cáo.

Dấu vân tay cấu hình đánh giá: b8febd9d2eff1064da113140bde06279056b3c3a8576c869bb6485acaf15e003. Test đã được đọc để đánh giá; nếu thay đổi cấu hình sau đó, phải lưu thí nghiệm mới và công khai việc đã xem test.

## PHỤ LỤC B. Trích đoạn thuật toán viết từ đầu

Hai trích đoạn minh họa phần giao/tỉa tập mục và tính xác suất Bernoulli NB; mã đầy đủ, kiểm tra và đối chiếu nằm trong source. Mỗi trích đoạn dưới 30 dòng. Việc có mã viết từ đầu không thay thế quy định nhóm phải tự thực hiện phần bắt buộc.

Apriori: giao bitset để đếm đồng xuất hiện; Bernoulli NB: tổng log-xác suất có mặt/vắng mặt và chuẩn hóa logsumexp. Nhóm cần tự giải thích dữ liệu đầu vào, smoothing, trường hợp biên và kết quả so thư viện.

```python
                        break
                    continue
                candidate = left + (right[-1],)
                if not all(tuple(subset) in previous for subset in combinations(candidate, size - 1)):
                    continue
                candidates += 1
                bits = current[left] & current[right]
                count = bits.bit_count()
                if count >= minimum:
                    following[candidate] = bits
                    counts[candidate] = count
        levels.append({"length": size, "candidates": candidates, "frequent": len(following), "seconds": perf_counter() - started})
        current = following
        if not current:
            break
    return counts, levels


```

```python
    def predict_proba(self, X):
        X = sparse.csr_matrix(X, dtype=float)
        if np.any((X.data != 0) & (X.data != 1)):
            raise ValueError("Bernoulli features must be binary")
        joint = np.asarray(X @ (self.feature_log_prob_ - self.negative_log_prob_).T)
        joint += self.negative_log_prob_.sum(axis=1) + self.class_log_prior_
        return np.exp(joint - logsumexp(joint, axis=1, keepdims=True))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]
```

## PHỤ LỤC C. Phân công và khai báo hỗ trợ AI

Công cụ: Codex/OpenAI. Phạm vi: thiết kế và mã pipeline, các thuật toán tham khảo viết từ đầu, kiểm tra, dashboard, biểu đồ, bản nháp văn bản, DOCX/PDF và slide. Không tuyên bố đây là mã hoặc diễn giải do sinh viên tự viết.

Mục 3.5 của hướng dẫn học phần không cho dùng AI sinh toàn bộ phần phải tự lập trình hoặc phần diễn giải kết quả. Vì bản tham khảo hiện có hỗ trợ AI ở những phần đó, nhóm cần tự thực hiện/kiểm chứng và xác nhận với giảng viên cách sử dụng trước khi nộp. Không xóa khai báo hoặc gán công lao giả.

Bảng dưới là chỗ điền thông tin thực tế; tỷ lệ đóng góp và chữ ký chưa có. Mỗi thành viên phải lập trình một phần D3/D4a/D4b/D4c, giải thích phần của mình và hiểu các phát hiện chính. Ngày thi và hạn nộp cụ thể chưa được cung cấp.

Bảng 10.1. PHỤ LỤC C. Phân công và khai báo hỗ trợ AI

Họ tên,MSSV,Phần phụ trách,Đóng góp/chữ ký

Chưa cung cấp,Chưa cung cấp,D3,Chưa xác nhận

Chưa cung cấp,Chưa cung cấp,D4a,Chưa xác nhận

Chưa cung cấp,Chưa cung cấp,D4b,Chưa xác nhận

Chưa cung cấp,Chưa cung cấp,D4c,Chưa xác nhận
