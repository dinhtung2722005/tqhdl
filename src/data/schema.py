"""Original MovieLens schema and codebooks; no learned preprocessing."""
from pathlib import Path
import pandas as pd

COLUMNS = {
    "ratings": ["user_id", "movie_id", "rating", "timestamp"],
    "users": ["user_id", "gender", "age", "occupation", "zip_code"],
    "movies": ["movie_id", "title", "genres"],
}
NUMERIC = {
    "ratings": ["user_id", "movie_id", "rating", "timestamp"],
    "users": ["user_id", "age", "occupation"],
    "movies": ["movie_id"],
}
AGE_LABELS = {1: "Dưới 18", 18: "18–24", 25: "25–34", 35: "35–44", 45: "45–49", 50: "50–55", 56: "56+"}
GENRES = {
    "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime", "Documentary",
    "Drama", "Fantasy", "Film-Noir", "Horror", "Musical", "Mystery", "Romance", "Sci-Fi",
    "Thriller", "War", "Western",
}
DICTIONARY = [
    ("ratings", "user_id", "integer", "Định danh", "Khóa tham chiếu users; không tính trung bình mã"),
    ("ratings", "movie_id", "integer", "Định danh", "Khóa tham chiếu movies; mã không liên tục"),
    ("ratings", "rating", "integer 1–5", "Thứ bậc", "Điểm sao; trung bình chỉ là tóm tắt quy ước, kèm phân bố/trung vị"),
    ("ratings", "timestamp", "integer", "Khoảng", "Giây Unix; chuyển UTC khi phân tích; không dùng làm tuổi dữ liệu"),
    ("users", "user_id", "integer", "Định danh", "Khóa chính bảng người dùng"),
    ("users", "gender", "string", "Định danh", "M/F theo mã nguồn"),
    ("users", "age", "integer code", "Thứ bậc", "Nhóm tuổi 1/18/25/35/45/50/56; không phải tuổi chính xác"),
    ("users", "occupation", "integer code 0–20", "Định danh", "Mã nghề; 0 là other/not specified, không tự coi là thiếu"),
    ("users", "zip_code", "string", "Định danh", "Giữ số 0 đầu; không tính trung bình hoặc ép thành số"),
    ("movies", "movie_id", "integer", "Định danh", "Khóa chính bảng phim"),
    ("movies", "title", "string", "Định danh", "Tên kèm năm; dữ liệu nhập thủ công có thể không nhất quán"),
    ("movies", "genres", "pipe-separated string", "Định danh đa nhãn", "Một phim thuộc nhiều thể loại; không nhân bản bảng đánh giá gốc"),
]


def load_raw(raw_dir: Path, encoding: str = "latin-1") -> dict[str, pd.DataFrame]:
    tables = {}
    for name, columns in COLUMNS.items():
        path = raw_dir / "ml-1m" / f"{name}.dat"
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}. Run scripts/download_data.py first.")
        frame = pd.read_csv(
            path, sep="::", engine="python", header=None, names=columns,
            dtype="string", encoding=encoding, keep_default_na=False, na_values=["", "?"],
        )
        malformed = {}
        for column in NUMERIC[name]:
            parsed = pd.to_numeric(frame[column], errors="coerce")
            non_integer = parsed.notna() & parsed.mod(1).ne(0)
            malformed[column] = int((frame[column].notna() & (parsed.isna() | non_integer)).sum())
            frame[column] = parsed.mask(non_integer).astype("Int64")
        frame.attrs["malformed_numeric"] = malformed
        tables[name] = frame
    return tables


def data_dictionary() -> pd.DataFrame:
    return pd.DataFrame(DICTIONARY, columns=["table", "column", "storage", "measurement_scale", "meaning"])
