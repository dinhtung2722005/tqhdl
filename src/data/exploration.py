"""Reproducible full-dataset descriptive tables, plots and a static report."""
from datetime import datetime, timezone
from pathlib import Path
import base64
import html
import json
import os

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[2] / ".cache/matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.data.acquisition import digest
from src.data.quality import audit_tables
from src.data.schema import AGE_LABELS, data_dictionary, load_raw
from src.project import write_json


def markdown_table(frame: pd.DataFrame) -> str:
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    rows = ["| " + " | ".join(map(cell, frame.columns)) + " |",
            "| " + " | ".join("---" for _ in frame.columns) + " |"]
    rows.extend("| " + " | ".join(map(cell, row)) + " |" for row in frame.itertuples(index=False, name=None))
    return "\n".join(rows)


def descriptive_stats(series: pd.Series, name: str) -> dict:
    values = series.astype(float)
    q1, median, q3 = values.quantile([.25, .5, .75])
    return {
        "measure": name, "count": int(values.count()), "mean": values.mean(),
        "median": median, "std": values.std(), "min": values.min(),
        "q1": q1, "q3": q3, "iqr": q3 - q1, "max": values.max(), "skew": values.skew(),
    }


def run_exploration(config: dict, root: Path) -> dict:
    raw = root / config["dataset"]["raw_dir"]
    settings = config["analysis"]
    report_dir = root / settings["report_dir"]
    tables_dir = root / settings["tables_dir"]
    figures_dir = root / settings["figures_dir"]
    for directory in (report_dir, tables_dir, figures_dir):
        directory.mkdir(parents=True, exist_ok=True)
    tables = load_raw(raw, config["dataset"]["encoding"])
    ratings, users, movies = (tables[name] for name in ("ratings", "users", "movies"))
    quality, column_quality = audit_tables(tables, config["dataset"]["expected_rows"])
    source_hashes = {f"{name}.dat": digest(raw / "ml-1m" / f"{name}.dat") for name in tables}
    manifest_path = raw / "source_manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        mismatches = [name for name, value in source_hashes.items() if manifest["sha256"].get(f"ml-1m/{name}") != value]
        quality["source_integrity"] = {"verified_against_manifest": True, "mismatched_files": mismatches}
        if mismatches:
            quality["blocking_issue_count"] += 1
    else:
        quality["source_integrity"] = {"verified_against_manifest": False, "mismatched_files": []}
        quality["blocking_issue_count"] += 1
    write_json(report_dir / "data_quality.json", quality)
    column_quality.to_csv(tables_dir / "column_quality.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(quality["checks"]).to_csv(tables_dir / "quality_checks.csv", index=False, encoding="utf-8-sig")
    data_dictionary().to_csv(tables_dir / "data_dictionary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(list(AGE_LABELS.items()), columns=["age_code", "age_group"]).to_csv(
        tables_dir / "age_codebook.csv", index=False, encoding="utf-8-sig")
    if quality["blocking_issue_count"]:
        # Preserve the raw audit, but never silently publish plots from inconsistent joins or altered input.
        raise ValueError("Blocking source/data checks failed; review reports/data_quality.json before continuing.")

    threshold = settings["liked_threshold"]
    dates = pd.to_datetime(ratings["timestamp"], unit="s", utc=True)
    liked = ratings["rating"].ge(threshold)
    user_counts = ratings.groupby("user_id").size().rename("rating_count")
    movie_counts = ratings.groupby("movie_id").size().reindex(movies["movie_id"].astype(int), fill_value=0).rename("rating_count")
    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "full_dataset_descriptive_only", "source_sha256": source_hashes,
        "ratings": len(ratings), "users": len(users), "catalog_movies": len(movies),
        "rated_movies": int(ratings["movie_id"].nunique()), "unrated_catalog_movies": int(movie_counts.eq(0).sum()),
        "liked_threshold": threshold, "liked_count": int(liked.sum()), "liked_percent": float(liked.mean() * 100),
        "rating_mean": float(ratings["rating"].mean()), "rating_median": float(ratings["rating"].median()),
        "min_ratings_per_user": int(user_counts.min()), "max_ratings_per_user": int(user_counts.max()),
        "date_min_utc": dates.min().isoformat(), "date_max_utc": dates.max().isoformat(),
        "observed_density_percent": float(len(ratings) / (len(users) * len(movies)) * 100),
        "missing_cells": int(column_quality["missing_count"].sum()),
        "duplicate_rating_pairs": int(ratings.duplicated(["user_id", "movie_id"]).sum()),
        "blocking_issue_count": quality["blocking_issue_count"],
    }
    write_json(report_dir / "eda_summary.json", summary)
    stats = pd.DataFrame([
        descriptive_stats(ratings["rating"], "rating_stars"),
        descriptive_stats(user_counts, "ratings_per_user"),
        descriptive_stats(movie_counts, "ratings_per_catalog_movie_including_zero"),
    ])
    stats.to_csv(tables_dir / "descriptive_statistics.csv", index=False, encoding="utf-8-sig")

    rating_distribution = ratings["rating"].value_counts().reindex(range(1, 6), fill_value=0).rename_axis("rating").reset_index(name="count")
    rating_distribution["percent"] = rating_distribution["count"] / len(ratings) * 100
    user_counts.reset_index().to_csv(tables_dir / "user_activity.csv", index=False, encoding="utf-8-sig")
    movie_activity = movies[["movie_id", "title"]].merge(movie_counts.reset_index(), on="movie_id", how="left", validate="one_to_one")
    movie_activity.to_csv(tables_dir / "movie_activity.csv", index=False, encoding="utf-8-sig")
    top_movies = movie_activity.sort_values(["rating_count", "movie_id"], ascending=[False, True]).head(settings["top_n"])
    # Genre expansion is a separate descriptive view; never write it back to the original rating table.
    movie_genres = movies[["movie_id", "genres"]].assign(genre=movies["genres"].str.split("|")).explode("genre")[["movie_id", "genre"]]
    genre_catalog = movie_genres.groupby("genre").size().sort_values(ascending=False).rename("movie_count").reset_index()
    genre_ratings = ratings[["user_id", "movie_id", "rating"]].merge(movie_genres, on="movie_id", validate="many_to_many")
    genre_ratings = genre_ratings.merge(users[["user_id", "age"]], on="user_id", validate="many_to_one")
    genre_ratings["liked"] = genre_ratings["rating"].ge(threshold)
    genre_age = genre_ratings.groupby(["genre", "age"], observed=True).agg(
        rating_count=("rating", "size"), mean_rating=("rating", "mean"), liked_rate=("liked", "mean"),
    ).reset_index()
    genre_age["liked_percent"] = genre_age["liked_rate"].astype(float) * 100
    heatmap = genre_age.pivot(index="genre", columns="age", values="liked_percent").reindex(columns=list(AGE_LABELS))
    monthly = dates.dt.strftime("%Y-%m").value_counts().sort_index().rename_axis("month_utc").reset_index(name="rating_count")
    age_distribution = users["age"].value_counts().reindex(AGE_LABELS, fill_value=0).rename_axis("age_code").reset_index(name="user_count")
    age_distribution["age_group"] = age_distribution["age_code"].map(AGE_LABELS)
    for filename, frame in {
        "rating_distribution": rating_distribution, "top_movies": top_movies,
        "genre_catalog": genre_catalog, "genre_age_statistics": genre_age,
        "ratings_by_month": monthly, "age_distribution": age_distribution,
    }.items():
        frame.to_csv(tables_dir / f"{filename}.csv", index=False, encoding="utf-8-sig")

    sns.set_theme(style="whitegrid", font="DejaVu Sans", context="notebook")
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    figures = []
    def save(fig, filename, caption):
        fig.tight_layout()
        path = figures_dir / filename
        fig.savefig(path, dpi=settings["plot_dpi"], bbox_inches="tight", facecolor="white")
        plt.close(fig)
        figures.append({"filename": filename, "caption": caption})

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(rating_distribution["rating"], rating_distribution["count"], color="#2563eb")
    ax.bar_label(bars, labels=[f"{value:.1f}%" for value in rating_distribution["percent"]], padding=3)
    ax.set(xticks=range(1, 6), xlabel="Điểm đánh giá (sao)", ylabel="Số đánh giá (lượt)",
           title=f"{summary['liked_percent']:.1f}% đánh giá đạt từ {threshold} sao trở lên")
    ax.set_ylim(0, rating_distribution["count"].max() * 1.16)
    save(fig, "01_rating_distribution.png", "Tỷ lệ tính trên các đánh giá quan sát được; không phải toàn bộ cặp người dùng–phim.")

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.hist(user_counts.to_numpy(dtype=int), bins=35, color="#0f766e", edgecolor="white")
    ax.set(xlabel="Số đánh giá mỗi người dùng (lượt)", ylabel="Số người dùng (người)",
           title=f"Trung vị hoạt động là {user_counts.median():.0f} đánh giá/người dùng")
    save(fig, "02_user_activity.png", f"Mỗi người dùng có từ {user_counts.min():,} đến {user_counts.max():,} đánh giá trong bộ gốc.")

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.hist(movie_counts.to_numpy(dtype=int), bins=40, color="#7c3aed", edgecolor="white")
    ax.set(xlabel="Số đánh giá mỗi phim (lượt)", ylabel="Số phim (phim)",
           title=f"{summary['unrated_catalog_movies']} phim trong danh mục chưa có đánh giá")
    save(fig, "03_movie_activity.png", "Mẫu số là toàn bộ phim trong movies.dat; phim chưa được đánh giá được giữ với số lượt bằng 0.")

    fig, ax = plt.subplots(figsize=(11, 7))
    display_movies = top_movies.iloc[::-1]
    ax.barh(display_movies["title"], display_movies["rating_count"], color="#2563eb")
    ax.set(xlabel="Số đánh giá (lượt)", ylabel="Phim", title=f"Phim có nhiều lượt đánh giá nhất đạt {top_movies['rating_count'].max():,} lượt")
    save(fig, "04_top_rated_movies.png", "Xếp hạng theo số lượt đánh giá, không phải theo chất lượng hay điểm trung bình.")

    fig, ax = plt.subplots(figsize=(10.5, 8))
    display_heatmap = heatmap.astype(float).rename(columns=AGE_LABELS)
    sns.heatmap(display_heatmap, ax=ax, cmap="YlGnBu", vmin=0, vmax=100, annot=True, fmt=".0f",
                cbar_kws={"label": "Đánh giá từ 4 sao (%)"})
    ax.set(xlabel="Nhóm tuổi theo mã nguồn", ylabel="Thể loại",
           title=f"Tỷ lệ thích theo thể loại–nhóm tuổi dao động {heatmap.min().min():.1f}–{heatmap.max().max():.1f}%")
    save(fig, "05_genre_age_heatmap.png", "Mỗi ô tính trên đánh giá của thể loại và nhóm tuổi tương ứng; số mẫu nằm trong genre_age_statistics.csv. Một phim có thể thuộc nhiều thể loại.")

    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    display_genres = genre_catalog.iloc[::-1]
    ax.barh(display_genres["genre"], display_genres["movie_count"], color="#0f766e")
    ax.set(xlabel="Số phim trong thể loại (phim)", ylabel="Thể loại",
           title=f"{genre_catalog.iloc[0]['genre']} có nhiều phim nhất: {genre_catalog.iloc[0]['movie_count']:,} phim")
    save(fig, "06_genre_catalog.png", "Đếm trên danh mục phim; một phim có thể được tính ở nhiều thể loại nên tổng các cột không bằng tổng phim.")

    fig, ax = plt.subplots(figsize=(11, 4.5))
    positions = np.arange(len(monthly))
    ax.plot(positions, monthly["rating_count"], color="#2563eb", marker="o", markersize=3)
    ticks = positions[::max(1, len(monthly) // 10)]
    peak = monthly.loc[monthly["rating_count"].idxmax()]
    ax.set(xticks=ticks, xticklabels=monthly.iloc[ticks]["month_utc"], xlabel="Tháng đánh giá (UTC)", ylabel="Số đánh giá (lượt)",
           title=f"Tháng {peak['month_utc']} có nhiều đánh giá nhất: {peak['rating_count']:,} lượt")
    ax.set_ylim(bottom=0)
    save(fig, "07_ratings_by_month.png", "Đây là thời điểm gửi đánh giá, không khẳng định thời điểm xem phim; biểu đồ chỉ mô tả, chưa dự báo chuỗi thời gian.")

    write_json(report_dir / "figure_manifest.json", {"scope": summary["scope"], "figures": figures})
    write_reports(report_dir, figures_dir, tables_dir, summary, quality, column_quality, stats, figures, config)
    return summary


def write_reports(report_dir, figures_dir, tables_dir, summary, quality, columns, stats, figures, config):
    overview = pd.DataFrame([
        ("Đánh giá", f"{summary['ratings']:,}"), ("Người dùng", f"{summary['users']:,}"),
        ("Phim trong danh mục", f"{summary['catalog_movies']:,}"), ("Phim có đánh giá", f"{summary['rated_movies']:,}"),
        ("Phim chưa có đánh giá", str(summary["unrated_catalog_movies"])),
        ("Tỷ lệ điểm ≥4", f"{summary['liked_percent']:.3f}%"),
        ("Mật độ đánh giá quan sát", f"{summary['observed_density_percent']:.3f}%"),
        ("Điểm trung bình / trung vị", f"{summary['rating_mean']:.3f} / {summary['rating_median']:.1f}"),
        ("Thời điểm đầu (UTC)", summary["date_min_utc"]), ("Thời điểm cuối (UTC)", summary["date_max_utc"]),
        ("Ô thiếu sau phân tích cú pháp", str(summary["missing_cells"])),
        ("Cặp người dùng–phim trùng", str(summary["duplicate_rating_pairs"])),
    ], columns=["Chỉ số", "Giá trị"])
    checks = pd.DataFrame(quality["checks"])
    table_sizes = pd.DataFrame([{"table": name, **values} for name, values in quality["tables"].items()])
    caveats = [
        "Phạm vi là toàn bộ dữ liệu gốc và chỉ phục vụ mô tả D2; chưa chia train/validation/test, chưa tạo dữ liệu sạch hay fit mô hình.",
        "Không sử dụng bảng thống kê toàn bộ này làm đặc trưng dự đoán. Ở bước sau, chia tập trước mọi tiền xử lý có học.",
        "Điểm sao có thứ bậc; trung bình được dùng như một quy ước tóm tắt và phải đọc cùng trung vị/phân bố.",
        "Mã tuổi là nhóm tuổi; nghề nghiệp và ID là định danh; mã vùng được giữ dưới dạng chuỗi có số 0 đầu.",
        "Chưa đánh giá là chưa biết; không phải không thích. Dữ liệu không phải lịch sử xem phim đầy đủ.",
        "Thể loại đa nhãn làm một đánh giá xuất hiện ở nhiều nhóm thể loại; không cộng các nhóm để suy ra tổng đánh giá.",
        "Thông tin nhân khẩu do người dùng tự khai và không được GroupLens kiểm chứng; mẫu không đại diện cho mọi khán giả.",
        "Cảnh báo mẫu mã vùng không đồng nghĩa dữ liệu sai. Bước này không xóa hay điền bất kỳ hàng nào.",
    ]
    discussion = [
        "Nhóm nhận xét mức lệch của số đánh giá theo người dùng/phim và tác động dự kiến lên ngưỡng support.",
        "Nhóm kiểm tra số mẫu của từng ô heatmap trước khi diễn giải khác biệt nhóm tuổi.",
        "Nếu không có giá trị thiếu, ghi nhận kết quả và xác nhận với giảng viên cách đáp ứng yêu cầu so sánh phương pháp xử lý thiếu.",
        "Chưa rút ra quan hệ nhân quả, chất lượng gợi ý hoặc kết luận mô hình từ khảo sát mô tả.",
    ]
    dictionary = data_dictionary()
    sections = [
        ("Tổng quan", overview), ("Kích thước các bảng", table_sizes),
        ("Từ điển dữ liệu và thang đo", dictionary), ("Chất lượng theo cột", columns),
        ("Kiểm tra hợp lệ và liên kết", checks), ("Thống kê mô tả", stats.round(4)),
    ]
    source = config["dataset"]["source_page"]
    md = ["# Khảo sát dữ liệu PT10 — MovieLens 1M", "", f"Sinh lúc UTC: {summary['generated_at_utc']}",
          "", f"Nguồn: {source}", "", "## Phạm vi và giới hạn", ""]
    md.extend(f"- {item}" for item in caveats)
    body = ["<h1>Khảo sát dữ liệu PT10 — MovieLens 1M</h1>",
            f"<p>Sinh lúc UTC: {html.escape(summary['generated_at_utc'])}</p>",
            f'<p>Nguồn: <a href="{html.escape(source)}">GroupLens — MovieLens 1M</a></p>',
            "<h2>Phạm vi và giới hạn</h2><ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in caveats) + "</ul>"]
    for title, frame in sections:
        md.extend(["", f"## {title}", "", markdown_table(frame)])
        body.extend([f"<h2>{html.escape(title)}</h2>", '<div class="table-wrap">', frame.to_html(index=False, escape=True, border=0), "</div>"])
    md.extend(["", "## Biểu đồ khám phá", ""])
    body.append("<h2>Biểu đồ khám phá</h2>")
    for figure in figures:
        filename, caption = figure["filename"], figure["caption"]
        md.extend([f"![{filename}](figures/{filename})", "", caption, ""])
        encoded = base64.b64encode((figures_dir / filename).read_bytes()).decode("ascii")
        body.append(f'<figure><img src="data:image/png;base64,{encoded}" alt="{html.escape(filename)}"><figcaption>{html.escape(caption)}</figcaption></figure>')
    md.extend(["## Nội dung nhóm cần tự thảo luận", "", *(f"- {item}" for item in discussion), "",
               "## Nguồn và truy vết", "", "- SHA-256 tệp đầu vào: `eda_summary.json` và `data/raw/source_manifest.json`.",
               "- Bảng dữ liệu cho biểu đồ: `reports/tables/`.",
               "- Trích dẫn: Harper & Konstan (2015), https://doi.org/10.1145/2827872.",
               "- Điều kiện sử dụng: README gốc của GroupLens; không tự phân phối lại dữ liệu.",
               "- Khai báo công cụ hỗ trợ: `reports/AI_USAGE.md`.", ""])
    body.append("<h2>Nội dung nhóm cần tự thảo luận</h2><ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in discussion) + "</ul>")
    body.append('<h2>Nguồn và truy vết</h2><p>Hash và cấu hình nguồn trong source_manifest.json/eda_summary.json; bảng số liệu trong reports/tables; khai báo công cụ ở reports/AI_USAGE.md.</p><p>Harper &amp; Konstan (2015), <a href="https://doi.org/10.1145/2827872">The MovieLens Datasets: History and Context</a>. Điều kiện sử dụng theo README gốc GroupLens.</p>')
    stylesheet = "body{font:16px/1.6 system-ui,sans-serif;color:#172033;background:#f6f8fc;margin:0}main{max-width:1120px;margin:auto;padding:32px;background:white}h1,h2{line-height:1.3}h2{margin-top:36px}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:9px;border:1px solid #dce2ed;text-align:left}th{background:#eaf0ff}figure{margin:24px 0}img{max-width:100%;height:auto}figcaption{color:#475569;font-size:14px}a{color:#1d4ed8}@media print{body,main{background:white}main{padding:0}figure{break-inside:avoid}}"
    document = '<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PT10 — Khảo sát MovieLens 1M</title><style>' + stylesheet + '</style></head><body><main>' + "\n".join(body) + "</main></body></html>"
    (report_dir / "eda_report.html").write_text(document, encoding="utf-8")
    (report_dir / "eda_report.md").write_text("\n".join(md), encoding="utf-8")
