"""Descriptive data-quality checks; never drops or imputes observations."""
import pandas as pd
from src.data.schema import AGE_LABELS, GENRES


def audit_tables(tables: dict[str, pd.DataFrame], expected_rows: dict) -> tuple[dict, pd.DataFrame]:
    ratings, users, movies = (tables[name] for name in ("ratings", "users", "movies"))
    columns = []
    table_summary = {}
    for name, frame in tables.items():
        numeric_errors = frame.attrs.get("malformed_numeric", {})
        table_summary[name] = {
            "rows": len(frame), "columns": len(frame.columns),
            "expected_rows": expected_rows[name],
            "row_count_matches": len(frame) == expected_rows[name],
            "duplicate_full_rows": int(frame.duplicated().sum()),
        }
        for column in frame:
            values = frame[column]
            blank = values.astype("string").str.strip().eq("").fillna(False)
            columns.append({
                "table": name, "column": column, "dtype": str(values.dtype),
                "missing_count": int(values.isna().sum()), "blank_count": int(blank.sum()),
                "malformed_numeric": numeric_errors.get(column, 0),
                "unique_count": int(values.nunique()),
                "missing_percent": round(float(values.isna().mean() * 100), 6),
            })

    checks = []
    def add(name, count, severity="error", note=""):
        checks.append({"check": name, "count": int(count), "severity": severity, "note": note})

    for name, frame in tables.items():
        add(f"{name}.missing_cells", frame.isna().sum().sum())
        add(f"{name}.malformed_numeric", sum(frame.attrs.get("malformed_numeric", {}).values()))
        add(f"{name}.duplicate_full_rows", frame.duplicated().sum())
        add(f"{name}.unexpected_row_count", int(len(frame) != expected_rows[name]))
    add("users.duplicate_primary_key", users["user_id"].duplicated().sum())
    add("movies.duplicate_primary_key", movies["movie_id"].duplicated().sum())
    add("ratings.duplicate_user_movie_pair", ratings.duplicated(["user_id", "movie_id"]).sum())
    add("ratings.orphan_user", (~ratings["user_id"].isin(users["user_id"])).sum())
    add("ratings.orphan_movie", (~ratings["movie_id"].isin(movies["movie_id"])).sum())
    add("ratings.outside_1_to_5", (~ratings["rating"].between(1, 5)).fillna(False).sum())
    dates = pd.to_datetime(ratings["timestamp"], unit="s", utc=True, errors="coerce")
    add("ratings.invalid_timestamp", (dates.isna() | ratings["timestamp"].lt(0).fillna(False)).sum())
    add("users.invalid_age_code", (~users["age"].isin(AGE_LABELS)).sum())
    add("users.invalid_gender_code", (~users["gender"].isin(["M", "F"])).sum())
    add("users.invalid_occupation_code", (~users["occupation"].between(0, 20)).fillna(False).sum())
    for name, column in (("users", "user_id"), ("movies", "movie_id")):
        add(f"{name}.non_positive_id", tables[name][column].le(0).fillna(False).sum())
    add("users.non_us_zip_pattern", (~users["zip_code"].str.fullmatch(r"\d{5}(-\d{4})?", na=False)).sum(),
        "warning", "Chỉ kiểm tra mẫu ZIP Mỹ; không đủ cơ sở kết luận sai hoặc xóa dữ liệu.")
    genre_parts = movies["genres"].str.split("|").explode()
    add("movies.unknown_genre", (~genre_parts.isin(GENRES)).sum())
    add("movies.title_without_year", (~movies["title"].str.contains(r"\(\d{4}\)\s*$", na=False)).sum(), "warning")
    add("movies.empty_title", movies["title"].str.strip().eq("").fillna(False).sum())
    add("movies.repeated_genre", movies["genres"].dropna().map(lambda value: len(value.split("|")) != len(set(value.split("|")))).sum())
    add("users.fewer_than_20_ratings", ratings.groupby("user_id").size().lt(20).sum(),
        "warning", "README mô tả mỗi người dùng có ít nhất 20 đánh giá trong bộ gốc.")

    can_join = not users["user_id"].duplicated().any() and not movies["movie_id"].duplicated().any()
    joined_rows = None
    if can_join:
        joined = ratings[["user_id", "movie_id"]].merge(users[["user_id"]], on="user_id", how="left", validate="many_to_one")
        joined = joined.merge(movies[["movie_id"]], on="movie_id", how="left", validate="many_to_one")
        joined_rows = len(joined)
    blocking = [item for item in checks if item["severity"] == "error" and item["count"] > 0]
    return {
        "scope": "full_dataset_descriptive_only",
        "tables": table_summary, "checks": checks,
        "join_rows": joined_rows, "join_preserves_rating_rows": joined_rows == len(ratings),
        "blocking_issue_count": len(blocking),
        "warning_check_count": sum(item["severity"] == "warning" and item["count"] > 0 for item in checks),
        "no_rows_removed_or_imputed": True,
    }, pd.DataFrame(columns)
