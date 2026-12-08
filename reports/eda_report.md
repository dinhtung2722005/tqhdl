# Khảo sát dữ liệu PT10 — MovieLens 1M

Sinh lúc UTC: 2026-12-08T04:21:31.991393+00:00

Nguồn: https://grouplens.org/datasets/movielens/1m/

## Phạm vi và giới hạn

- Phạm vi là toàn bộ dữ liệu gốc và chỉ phục vụ mô tả D2; chưa chia train/validation/test, chưa tạo dữ liệu sạch hay fit mô hình.
- Không sử dụng bảng thống kê toàn bộ này làm đặc trưng dự đoán. Ở bước sau, chia tập trước mọi tiền xử lý có học.
- Điểm sao có thứ bậc; trung bình được dùng như một quy ước tóm tắt và phải đọc cùng trung vị/phân bố.
- Mã tuổi là nhóm tuổi; nghề nghiệp và ID là định danh; mã vùng được giữ dưới dạng chuỗi có số 0 đầu.
- Chưa đánh giá là chưa biết; không phải không thích. Dữ liệu không phải lịch sử xem phim đầy đủ.
- Thể loại đa nhãn làm một đánh giá xuất hiện ở nhiều nhóm thể loại; không cộng các nhóm để suy ra tổng đánh giá.
- Thông tin nhân khẩu do người dùng tự khai và không được GroupLens kiểm chứng; mẫu không đại diện cho mọi khán giả.
- Cảnh báo mẫu mã vùng không đồng nghĩa dữ liệu sai. Bước này không xóa hay điền bất kỳ hàng nào.

## Tổng quan

| Chỉ số | Giá trị |
| --- | --- |
| Đánh giá | 1,000,209 |
| Người dùng | 6,040 |
| Phim trong danh mục | 3,883 |
| Phim có đánh giá | 3,706 |
| Phim chưa có đánh giá | 177 |
| Tỷ lệ điểm ≥4 | 57.516% |
| Mật độ đánh giá quan sát | 4.265% |
| Điểm trung bình / trung vị | 3.582 / 4.0 |
| Thời điểm đầu (UTC) | 2000-04-25T23:05:32+00:00 |
| Thời điểm cuối (UTC) | 2003-02-28T17:49:50+00:00 |
| Ô thiếu sau phân tích cú pháp | 0 |
| Cặp người dùng–phim trùng | 0 |

## Kích thước các bảng

| table | rows | columns | expected_rows | row_count_matches | duplicate_full_rows |
| --- | --- | --- | --- | --- | --- |
| ratings | 1000209 | 4 | 1000209 | True | 0 |
| users | 6040 | 5 | 6040 | True | 0 |
| movies | 3883 | 3 | 3883 | True | 0 |

## Từ điển dữ liệu và thang đo

| table | column | storage | measurement_scale | meaning |
| --- | --- | --- | --- | --- |
| ratings | user_id | integer | Định danh | Khóa tham chiếu users; không tính trung bình mã |
| ratings | movie_id | integer | Định danh | Khóa tham chiếu movies; mã không liên tục |
| ratings | rating | integer 1–5 | Thứ bậc | Điểm sao; trung bình chỉ là tóm tắt quy ước, kèm phân bố/trung vị |
| ratings | timestamp | integer | Khoảng | Giây Unix; chuyển UTC khi phân tích; không dùng làm tuổi dữ liệu |
| users | user_id | integer | Định danh | Khóa chính bảng người dùng |
| users | gender | string | Định danh | M/F theo mã nguồn |
| users | age | integer code | Thứ bậc | Nhóm tuổi 1/18/25/35/45/50/56; không phải tuổi chính xác |
| users | occupation | integer code 0–20 | Định danh | Mã nghề; 0 là other/not specified, không tự coi là thiếu |
| users | zip_code | string | Định danh | Giữ số 0 đầu; không tính trung bình hoặc ép thành số |
| movies | movie_id | integer | Định danh | Khóa chính bảng phim |
| movies | title | string | Định danh | Tên kèm năm; dữ liệu nhập thủ công có thể không nhất quán |
| movies | genres | pipe-separated string | Định danh đa nhãn | Một phim thuộc nhiều thể loại; không nhân bản bảng đánh giá gốc |

## Chất lượng theo cột

| table | column | dtype | missing_count | blank_count | malformed_numeric | unique_count | missing_percent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ratings | user_id | Int64 | 0 | 0 | 0 | 6040 | 0.0 |
| ratings | movie_id | Int64 | 0 | 0 | 0 | 3706 | 0.0 |
| ratings | rating | Int64 | 0 | 0 | 0 | 5 | 0.0 |
| ratings | timestamp | Int64 | 0 | 0 | 0 | 458455 | 0.0 |
| users | user_id | Int64 | 0 | 0 | 0 | 6040 | 0.0 |
| users | gender | string | 0 | 0 | 0 | 2 | 0.0 |
| users | age | Int64 | 0 | 0 | 0 | 7 | 0.0 |
| users | occupation | Int64 | 0 | 0 | 0 | 21 | 0.0 |
| users | zip_code | string | 0 | 0 | 0 | 3439 | 0.0 |
| movies | movie_id | Int64 | 0 | 0 | 0 | 3883 | 0.0 |
| movies | title | string | 0 | 0 | 0 | 3883 | 0.0 |
| movies | genres | string | 0 | 0 | 0 | 301 | 0.0 |

## Kiểm tra hợp lệ và liên kết

| check | count | severity | note |
| --- | --- | --- | --- |
| ratings.missing_cells | 0 | error |  |
| ratings.malformed_numeric | 0 | error |  |
| ratings.duplicate_full_rows | 0 | error |  |
| ratings.unexpected_row_count | 0 | error |  |
| users.missing_cells | 0 | error |  |
| users.malformed_numeric | 0 | error |  |
| users.duplicate_full_rows | 0 | error |  |
| users.unexpected_row_count | 0 | error |  |
| movies.missing_cells | 0 | error |  |
| movies.malformed_numeric | 0 | error |  |
| movies.duplicate_full_rows | 0 | error |  |
| movies.unexpected_row_count | 0 | error |  |
| users.duplicate_primary_key | 0 | error |  |
| movies.duplicate_primary_key | 0 | error |  |
| ratings.duplicate_user_movie_pair | 0 | error |  |
| ratings.orphan_user | 0 | error |  |
| ratings.orphan_movie | 0 | error |  |
| ratings.outside_1_to_5 | 0 | error |  |
| ratings.invalid_timestamp | 0 | error |  |
| users.invalid_age_code | 0 | error |  |
| users.invalid_gender_code | 0 | error |  |
| users.invalid_occupation_code | 0 | error |  |
| users.non_positive_id | 0 | error |  |
| movies.non_positive_id | 0 | error |  |
| users.non_us_zip_pattern | 15 | warning | Chỉ kiểm tra mẫu ZIP Mỹ; không đủ cơ sở kết luận sai hoặc xóa dữ liệu. |
| movies.unknown_genre | 0 | error |  |
| movies.title_without_year | 0 | warning |  |
| movies.empty_title | 0 | error |  |
| movies.repeated_genre | 0 | error |  |
| users.fewer_than_20_ratings | 0 | warning | README mô tả mỗi người dùng có ít nhất 20 đánh giá trong bộ gốc. |

## Thống kê mô tả

| measure | count | mean | median | std | min | q1 | q3 | iqr | max | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rating_stars | 1000209 | 3.5816 | 4.0 | 1.1171 | 1.0 | 3.0 | 4.0 | 1.0 | 5.0 | -0.5536 |
| ratings_per_user | 6040 | 165.5975 | 96.0 | 192.747 | 20.0 | 44.0 | 208.0 | 164.0 | 2314.0 | 2.7446 |
| ratings_per_catalog_movie_including_zero | 3883 | 257.5867 | 109.0 | 379.391 | 0.0 | 26.0 | 330.0 | 304.0 | 3428.0 | 2.8676 |

## Biểu đồ khám phá

![01_rating_distribution.png](figures/01_rating_distribution.png)

Tỷ lệ tính trên các đánh giá quan sát được; không phải toàn bộ cặp người dùng–phim.

![02_user_activity.png](figures/02_user_activity.png)

Mỗi người dùng có từ 20 đến 2,314 đánh giá trong bộ gốc.

![03_movie_activity.png](figures/03_movie_activity.png)

Mẫu số là toàn bộ phim trong movies.dat; phim chưa được đánh giá được giữ với số lượt bằng 0.

![04_top_rated_movies.png](figures/04_top_rated_movies.png)

Xếp hạng theo số lượt đánh giá, không phải theo chất lượng hay điểm trung bình.

![05_genre_age_heatmap.png](figures/05_genre_age_heatmap.png)

Mỗi ô tính trên đánh giá của thể loại và nhóm tuổi tương ứng; số mẫu nằm trong genre_age_statistics.csv. Một phim có thể thuộc nhiều thể loại.

![06_genre_catalog.png](figures/06_genre_catalog.png)

Đếm trên danh mục phim; một phim có thể được tính ở nhiều thể loại nên tổng các cột không bằng tổng phim.

![07_ratings_by_month.png](figures/07_ratings_by_month.png)

Đây là thời điểm gửi đánh giá, không khẳng định thời điểm xem phim; biểu đồ chỉ mô tả, chưa dự báo chuỗi thời gian.

## Nội dung nhóm cần tự thảo luận

- Nhóm nhận xét mức lệch của số đánh giá theo người dùng/phim và tác động dự kiến lên ngưỡng support.
- Nhóm kiểm tra số mẫu của từng ô heatmap trước khi diễn giải khác biệt nhóm tuổi.
- Nếu không có giá trị thiếu, ghi nhận kết quả và xác nhận với giảng viên cách đáp ứng yêu cầu so sánh phương pháp xử lý thiếu.
- Chưa rút ra quan hệ nhân quả, chất lượng gợi ý hoặc kết luận mô hình từ khảo sát mô tả.

## Nguồn và truy vết

- SHA-256 tệp đầu vào: `eda_summary.json` và `data/raw/source_manifest.json`.
- Bảng dữ liệu cho biểu đồ: `reports/tables/`.
- Trích dẫn: Harper & Konstan (2015), https://doi.org/10.1145/2827872.
- Điều kiện sử dụng: README gốc của GroupLens; không tự phân phối lại dữ liệu.
- Khai báo công cụ hỗ trợ: `reports/AI_USAGE.md`.
