"""History features: strictly earlier timestamp for training, frozen history for evaluation."""
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["user_log_count", "user_mean", "user_like_rate", "user_std", "movie_log_count", "movie_mean", "movie_like_rate", "movie_std", "year", "new_user", "new_movie"]


def history_stats(frame, key):
    temporary = frame[[key, "timestamp", "rating"]].copy()
    temporary["liked"] = temporary.rating.ge(4).astype(int)
    temporary["squared"] = temporary.rating.astype(float).pow(2)
    return temporary.groupby([key, "timestamp"], sort=True).agg(n=("rating", "size"), total=("rating", "sum"), likes=("liked", "sum"), squares=("squared", "sum"))


def _derived(values, prefix):
    n = values.n.to_numpy(dtype=float)
    mean = np.divide(values.total, n, out=np.full(len(n), 3.5), where=n > 0)
    rate = np.divide(values.likes, n, out=np.full(len(n), .5), where=n > 0)
    variance = np.divide(values.squares, n, out=np.zeros(len(n)), where=n > 0) - mean ** 2
    return pd.DataFrame({f"{prefix}_log_count": np.log1p(n), f"{prefix}_mean": mean,
                         f"{prefix}_like_rate": rate, f"{prefix}_std": np.sqrt(np.maximum(variance, 0)),
                         f"new_{prefix}": (n == 0).astype(float)})


def history_features(frame, key, prefix, reference=None):
    if reference is None:
        grouped = history_stats(frame, key)
        previous = grouped.groupby(level=0).cumsum() - grouped
        ordered = frame[[key, "timestamp"]].merge(previous.reset_index(), on=[key, "timestamp"], how="left", validate="many_to_one", sort=False)
    else:
        stats = history_stats(reference, key).groupby(level=0).sum()
        ordered = frame[[key]].merge(stats, on=key, how="left", validate="many_to_one", sort=False).fillna(0)
    return _derived(ordered, prefix)


class FeatureBuilder:
    """No user/movie ID numeric predictor; static genre indicators plus permitted history."""
    def __init__(self, users, movies):
        self.users = users[["user_id", "age", "occupation", "gender"]].copy()
        self.movies = movies[["movie_id", "title", "genres"]].copy()
        self.genre_names = sorted(set("|".join(movies.genres).split("|")))

    def _raw(self, frame, reference=None):
        frame = frame.reset_index(drop=True)
        static = frame[["user_id", "movie_id"]].merge(self.users, on="user_id", how="left", validate="many_to_one")
        static = static.merge(self.movies, on="movie_id", how="left", validate="many_to_one")
        parts = [history_features(frame, "user_id", "user", reference), history_features(frame, "movie_id", "movie", reference)]
        numeric = pd.concat(parts, axis=1)
        numeric["year"] = pd.to_numeric(static.title.str.extract(r"\((\d{4})\)\s*$", expand=False), errors="coerce").fillna(1900)
        genre = static.genres.str.get_dummies(sep="|").reindex(columns=self.genre_names, fill_value=0).to_numpy(dtype=np.float32)
        categories = static[["age", "occupation", "gender"]].astype(str)
        return numeric[NUMERIC].to_numpy(dtype=np.float32), categories, genre

    def fit_transform(self, train):
        self.reference = train[["user_id", "movie_id", "rating", "timestamp"]].copy()
        numeric, categories, genre = self._raw(train)
        self.encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=True, dtype=np.float32)
        categorical = self.encoder.fit_transform(categories)
        self.scaler = StandardScaler().fit(numeric)
        self.thresholds = np.median(numeric, axis=0)
        self.feature_names = [*NUMERIC, *self.encoder.get_feature_names_out(), *self.genre_names]
        return self._assemble(numeric, categorical, genre)

    def transform(self, frame):
        numeric, categories, genre = self._raw(frame, self.reference)
        return self._assemble(numeric, self.encoder.transform(categories), genre)

    def _assemble(self, numeric, categorical, genre):
        continuous = sparse.hstack([self.scaler.transform(numeric), categorical, genre], format="csr", dtype=np.float32)
        binary = sparse.hstack([numeric > self.thresholds, categorical, genre], format="csr", dtype=np.float32)
        return continuous, binary
