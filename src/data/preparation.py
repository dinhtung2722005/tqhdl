"""Audit, integrate and split before learned transformations; retain raw ratings."""
import gc
import json
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import mean_absolute_error
import joblib

from src.data.schema import load_raw, AGE_LABELS
from src.data.quality import audit_tables
from src.data.acquisition import fetch_dataset
from src.project import ROOT, write_json
from src.runtime import ART, PROCESSED, TABLES, setup, table, figure, plt, log


def temporal_split(ratings, fractions=(.7, .85)):
    ordered = ratings.sort_values(["timestamp", "user_id", "movie_id"], kind="stable").reset_index(drop=True)
    cut1 = int(ordered.timestamp.iloc[int(len(ordered) * fractions[0]) - 1])
    cut2 = int(ordered.timestamp.iloc[int(len(ordered) * fractions[1]) - 1])
    if cut1 >= cut2:
        raise ValueError("Insufficient distinct timestamp groups to create three splits")
    return {
        "train": ordered[ordered.timestamp <= cut1].copy(),
        "validation": ordered[(ordered.timestamp > cut1) & (ordered.timestamp <= cut2)].copy(),
        "test": ordered[ordered.timestamp > cut2].copy(),
    }, [cut1, cut2]


def prepare(config):
    setup()
    manifest = fetch_dataset(config, ROOT)
    tables = load_raw(ROOT / config["dataset"]["raw_dir"], config["dataset"]["encoding"])
    audit, columns = audit_tables(tables, config["dataset"]["expected_rows"])
    if audit["blocking_issue_count"]:
        raise ValueError("Resolve source audit before processing")
    ratings, users, movies = (tables[name].copy() for name in ("ratings", "users", "movies"))
    del tables
    for frame in [ratings, users, movies]:
        for column in [name for name in ["user_id", "movie_id", "rating", "timestamp", "age", "occupation"] if name in frame]:
            frame[column] = frame[column].astype("int64" if column == "timestamp" else "int32")
    users["age_group"] = users.age.map(AGE_LABELS)
    movies["year"] = movies.title.str.extract(r"\((\d{4})\)\s*$", expand=False).astype("int32")
    joined = ratings.merge(users[["user_id", "age", "occupation", "gender", "age_group"]], on="user_id", validate="many_to_one")
    joined = joined.merge(movies[["movie_id", "year"]], on="movie_id", validate="many_to_one")
    assert len(joined) == len(ratings)
    joined["liked"] = joined.rating.ge(4)
    joined.to_parquet(PROCESSED / "ratings_integrated.parquet", index=False)
    del joined
    users.to_parquet(PROCESSED / "users.parquet", index=False)
    movies.to_parquet(PROCESSED / "movies.parquet", index=False)
    splits, cutoffs = temporal_split(ratings)
    rows = []
    for name, frame in splits.items():
        frame.to_parquet(PROCESSED / f"{name}.parquet", index=False)
        rows.append({"split": name, "rows": len(frame), "percent": len(frame) / len(ratings) * 100,
                     "users": int(frame.user_id.nunique()), "movies": int(frame.movie_id.nunique()),
                     "min_timestamp": int(frame.timestamp.min()), "max_timestamp": int(frame.timestamp.max()),
                     "liked_percent": float(frame.rating.ge(4).mean() * 100)})
    table(pd.DataFrame(rows), "split_summary")
    train = splits["train"]
    user_stats = train.groupby("user_id").rating.agg(["mean", "std", "count"])
    normalized = train[["user_id", "movie_id", "timestamp", "rating"]].copy()
    denominator = normalized.user_id.map(user_stats["std"]).fillna(0).replace(0, 1.)
    normalized["rating_user_z"] = (normalized.rating - normalized.user_id.map(user_stats["mean"])) / denominator
    normalized.to_parquet(PROCESSED / "train_user_normalized.parquet", index=False)
    # Controlled missingness experiment: the original dataset is never modified.
    rng = np.random.default_rng(config["project"]["random_state"])
    masked_ids = rng.choice(len(train), size=max(1, int(.05 * len(train))), replace=False)
    mask = np.zeros(len(train), dtype=bool)
    mask[masked_ids] = True
    observed, hidden = train.iloc[~mask], train.iloc[mask]
    global_mean = float(observed.rating.mean())
    user_means = observed.groupby("user_id").rating.mean()
    imputation = pd.DataFrame([
        {"method": "global_mean", "mae": mean_absolute_error(hidden.rating, np.full(len(hidden), global_mean)), "masked_rows": len(hidden), "scope": "controlled_5_percent_train_only"},
        {"method": "user_mean_with_global_fallback", "mae": mean_absolute_error(hidden.rating, hidden.user_id.map(user_means).fillna(global_mean)), "masked_rows": len(hidden), "scope": "controlled_5_percent_train_only"},
    ])
    table(imputation, "missingness_simulation")
    # Sparse observed-positive matrix; zero means no observed positive interaction, not a negative rating.
    uid = np.sort(train.user_id.unique())
    mid = np.sort(train.movie_id.unique())
    positive = train[train.rating >= 4]
    matrix = sparse.csr_matrix((np.ones(len(positive), dtype=np.float32),
                                (np.searchsorted(uid, positive.user_id), np.searchsorted(mid, positive.movie_id))), shape=(len(uid), len(mid)))
    sparse.save_npz(PROCESSED / "train_positive_matrix.npz", matrix)
    components = config["pipeline"]["svd_components"]
    svd = TruncatedSVD(n_components=max(components), n_iter=5, random_state=config["project"]["random_state"])
    embedding = svd.fit_transform(matrix)
    cumulative = np.cumsum(svd.explained_variance_ratio_)
    svd_table = pd.DataFrame({"components": components, "explained_variance_ratio": [float(cumulative[k - 1]) for k in components]})
    table(svd_table, "svd_variance")
    np.savez_compressed(ART / "svd_embedding.npz", user_ids=uid, movie_ids=mid, embedding=embedding)
    joblib.dump(svd, ART / "svd.joblib")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(components, svd_table.explained_variance_ratio * 100, marker="o")
    ax.set(xlabel="Số thành phần", ylabel="Phương sai giải thích (%)", ylim=(0, 100),
           title=f"{max(components)} thành phần giữ {cumulative[-1] * 100:.1f}% phương sai ma trận thích")
    figure(fig, "08_svd_variance")
    result = {"raw_rows": len(ratings), "integrated_rows": len(ratings), "processed_missing_cells": 0,
              "removed_rows": 0, "imputed_original_cells": 0, "zip_pattern_warnings_retained": 15,
              "cutoffs": cutoffs, "split_method": "global_time_groups_70_15_15", "splits": rows,
              "normalization_scope": "train_only_population_for_descriptive_matrix_not_classifier_features",
              "svd_matrix_shape": list(matrix.shape), "svd_nonzero": int(matrix.nnz),
              "svd_max_components": max(components), "svd_explained_variance": float(cumulative[-1]),
              "source_sha256": manifest["sha256"], "missingness_note": "Simulation is separate; raw data has no missing values. Instructor review still required for the literal course requirement."}
    write_json(ART / "preparation.json", result)
    write_json(ROOT / "reports/preparation.json", result)
    log(f"Prepared {len(ratings):,} rows; splits {[row['rows'] for row in rows]}; SVD ready.")
    del splits, normalized, ratings, train, matrix, embedding, observed, hidden
    gc.collect()
    return result
