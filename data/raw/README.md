# Dữ liệu gốc MovieLens 1M

Chạy `python scripts/download_data.py` từ môi trường dự án để ưu tiên tải từ GroupLens, kiểm tra SHA-256 đã chốt, kiểm tra ZIP và ghi SHA-256 từng tệp vào `source_manifest.json`.

SHA-256 bản ZIP gốc được đối chiếu với danh mục checksum của TensorFlow Datasets: https://raw.githubusercontent.com/tensorflow/datasets/master/tensorflow_datasets/url_checksums/movielens.txt. Nếu máy chủ GroupLens lỗi chứng chỉ, script dùng bản sao GitHub cố định theo commit trong `config.yaml` và vẫn bắt buộc khớp đúng SHA-256 bản gốc trước giải nén. Không bỏ qua xác thực HTTPS. Manifest ghi URL thực tế đã tải và các đường tải lỗi; MD5 trong manifest là giá trị tính cục bộ để truy vết, không tuyên bố đã đối chiếu MD5 từ máy chủ khi máy chủ không truy cập được.

- Nguồn: https://grouplens.org/datasets/movielens/1m/
- Điều kiện sử dụng: https://files.grouplens.org/datasets/movielens/ml-1m-README.txt
- Đọc `ml-1m/README` đi kèm bộ dữ liệu. Không mặc định giấy phép là CC0 hoặc MIT.
- GroupLens yêu cầu trích dẫn và không cho phép phân phối lại dữ liệu nếu chưa có phép riêng. Khi bàn giao, ưu tiên script tải và liên kết nguồn; xác nhận cách nộp dữ liệu với giảng viên.
- Không sửa trực tiếp các tệp gốc. Các tệp ZIP, DAT và manifest cục bộ được bỏ qua bởi Git.

Trích dẫn: F. Maxwell Harper and Joseph A. Konstan (2015), *The MovieLens Datasets: History and Context*, ACM TiiS 5(4), Article 19. https://doi.org/10.1145/2827872
