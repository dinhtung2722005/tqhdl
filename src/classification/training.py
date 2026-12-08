"""Time-group CV and validation-only model/threshold selection."""
import gc
import json
from time import perf_counter
import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import roc_auc_score, f1_score

from src.classification.naive_bayes import BernoulliNBReference
from src.features.history import FeatureBuilder
from src.project import write_json
from src.runtime import ART, PROCESSED, setup, table, log


def fit_candidate(name, parameter, continuous, binary, y):
    if name == "bernoulli_nb":
        return BernoulliNBReference(alpha=parameter).fit(binary, y)
    return LogisticRegression(C=parameter, max_iter=250, solver="lbfgs", random_state=42).fit(continuous, y)


def train_classifiers(config):
    setup()
    train = pd.read_parquet(PROCESSED / "train.parquet")
    validation = pd.read_parquet(PROCESSED / "validation.parquet")
    users = pd.read_parquet(PROCESSED / "users.parquet")
    movies = pd.read_parquet(PROCESSED / "movies.parquet")
    settings = config["pipeline"]
    candidates = [("bernoulli_nb", value) for value in settings["nb_alpha"]] + [("logistic", value) for value in settings["logistic_c"]]
    times = np.sort(train.timestamp.unique())
    results = []
    for fold, (left, right) in enumerate(TimeSeriesSplit(n_splits=settings["cv_folds"]).split(times), 1):
        first = train[train.timestamp <= times[left[-1]]]
        second = train[(train.timestamp >= times[right[0]]) & (train.timestamp <= times[right[-1]])]
        assert first.timestamp.max() < second.timestamp.min()
        started = perf_counter()
        builder = FeatureBuilder(users, movies)
        x_cont, x_binary = builder.fit_transform(first)
        v_cont, v_binary = builder.transform(second)
        y, target = first.rating.ge(4).to_numpy(), second.rating.ge(4).to_numpy()
        for name, parameter in candidates:
            model = fit_candidate(name, parameter, x_cont, x_binary, y)
            probability = model.predict_proba(v_binary if name == "bernoulli_nb" else v_cont)[:, 1]
            row = {"fold": fold, "model": name, "parameter": parameter, "train_rows": len(first), "validation_rows": len(second),
                   "train_end": int(first.timestamp.max()), "validation_start": int(second.timestamp.min()),
                   "roc_auc": roc_auc_score(target, probability), "f1": f1_score(target, probability >= .5),
                   "seconds_from_fold_start": perf_counter() - started}
            results.append(row)
            log(f"CV {fold} {name}({parameter}): AUC={row['roc_auc']:.4f}")
            del model
        del builder, x_cont, x_binary, v_cont, v_binary, first, second
        gc.collect()
    cv = pd.DataFrame(results)
    table(cv, "classification_cv")
    means = cv.groupby(["model", "parameter"], as_index=False).agg(mean_auc=("roc_auc", "mean"), mean_f1=("f1", "mean"))
    table(means, "classification_cv_summary")
    chosen = means.sort_values(["mean_auc", "model", "parameter"], ascending=[False, True, True]).drop_duplicates("model")
    params = {row.model: float(row.parameter) for row in chosen.itertuples()}
    builder = FeatureBuilder(users, movies)
    x_cont, x_binary = builder.fit_transform(train)
    v_cont, v_binary = builder.transform(validation)
    y, target = train.rating.ge(4).to_numpy(), validation.rating.ge(4).to_numpy()
    models, thresholds, val_rows = {}, {}, []
    for name, parameter in params.items():
        model = fit_candidate(name, parameter, x_cont, x_binary, y)
        probability = model.predict_proba(v_binary if name == "bernoulli_nb" else v_cont)[:, 1]
        options = [(f1_score(target, probability >= threshold), float(threshold)) for threshold in settings["classification_thresholds"]]
        best_f1, threshold = max(options, key=lambda pair: (pair[0], -abs(pair[1] - .5)))
        thresholds[name] = threshold
        models[name] = model
        val_rows.append({"model": name, "parameter": parameter, "threshold": threshold, "f1": best_f1, "roc_auc": roc_auc_score(target, probability)})
    library = BernoulliNB(alpha=params["bernoulli_nb"], binarize=None).fit(x_binary, y)
    difference = float(np.max(np.abs(library.predict_proba(v_binary) - models["bernoulli_nb"].predict_proba(v_binary))))
    if difference > 1e-9:
        raise ValueError(f"Custom Bernoulli NB does not match library: {difference}")
    models["baseline"] = DummyClassifier(strategy="most_frequent").fit(x_cont, y)
    thresholds["baseline"] = .5
    selected = chosen.iloc[0]["model"]
    selection = {"selected_model": selected, "selection_metric": "mean_time_group_cv_roc_auc", "parameters": params,
                 "thresholds": thresholds, "nb_max_probability_difference": difference,
                 "fit_scope": "train_only; validation frozen history; test not accessed", "train_rows": len(train),
                 "features": builder.feature_names, "validation": val_rows, "cv_folds": settings["cv_folds"]}
    table(pd.DataFrame(val_rows), "classification_validation")
    joblib.dump({"builder": builder, "models": models, "selection": selection}, ART / "classifiers.joblib", compress=3)
    if "logistic" in models:
        coefficients = pd.DataFrame({"feature": builder.feature_names, "coefficient": models["logistic"].coef_[0]})
        table(coefficients.reindex(coefficients.coefficient.abs().sort_values(ascending=False).index), "logistic_coefficients")
    write_json(ART / "classifier_selection.json", selection)
    log(f"Classifier selected by CV: {selected}; custom/library NB max difference {difference:.3g}")
    del models, builder, x_cont, x_binary, v_cont, v_binary, library
    gc.collect()
    return selection
