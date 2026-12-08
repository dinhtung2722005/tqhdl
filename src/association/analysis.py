"""Apriori survey and recommendation selection using train/validation only."""
import json
from time import perf_counter
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import fpgrowth
from mlxtend.preprocessing import TransactionEncoder

from src.association.apriori import apriori, generate_rules
from src.recommendation.engine import RuleRecommender, evaluate_recommendations
from src.runtime import ART, PROCESSED, setup, table, figure, plt, log
from src.project import write_json


def analyse_rules(config, support_override=None):
    setup()
    if support_override is not None:
        return preview_support(config, support_override)
    train = pd.read_parquet(PROCESSED / "train.parquet")
    validation = pd.read_parquet(PROCESSED / "validation.parquet")
    movies = pd.read_parquet(PROCESSED / "movies.parquet")
    settings = config["pipeline"]
    user_ids = np.sort(train.user_id.unique())
    liked = train[train.rating >= 4]
    frequencies = liked.groupby("movie_id").size().sort_values(ascending=False, kind="stable")
    retained = set(map(int, frequencies.head(settings["rule_movie_cap"]).index))
    baskets = liked.groupby("user_id").movie_id.agg(set).reindex(user_ids).map(lambda value: set() if not isinstance(value, set) else value)
    transactions = [sorted(set(map(int, basket)).intersection(retained)) for basket in baskets]
    catalog = sorted(map(int, train.movie_id.unique()))
    popularity_frame = train.groupby("movie_id").agg(rating_count=("rating", "size"), liked_count=("rating", lambda values: int(values.ge(4).sum())), mean_rating=("rating", "mean")).reset_index()
    popularity_frame = popularity_frame.sort_values(["liked_count", "rating_count", "movie_id"], ascending=[False, False, True])
    popularity = list(map(int, popularity_frame.movie_id))
    table(popularity_frame.merge(movies[["movie_id", "title", "genres"]], on="movie_id", validate="one_to_one"), "train_movie_popularity")
    surveys, candidates = [], {}
    supports = [support_override] if support_override is not None else settings["support_grid"]
    for support in supports:
        started = perf_counter()
        counts, levels = apriori(transactions, min_support=support, max_length=settings["rule_max_length"])
        custom_seconds = perf_counter() - started
        for confidence in settings["confidence_grid"]:
            rules = generate_rules(counts, len(transactions), min_confidence=confidence, min_lift=settings["min_lift"])
            engine = RuleRecommender(rules, popularity, catalog)
            validation_metrics = evaluate_recommendations(engine, train, validation, k=settings["top_k"])
            rule_metrics = validation_metrics[0]
            key = f"s{support}_c{confidence}"
            candidates[key] = {"rules": rules, "support": support, "confidence": confidence, "counts": counts, "levels": levels}
            surveys.append({"key": key, "min_support": support, "min_confidence": confidence, "frequent_itemsets": len(counts),
                            "rules": len(rules), "seconds_apriori": custom_seconds, **{f"validation_{k}": v for k, v in rule_metrics.items() if k not in ["strategy"]}})
            log(f"Rules {key}: {len(rules)} rules, validation Recall@{settings['top_k']}={rule_metrics['recall_at_k']:.4f}")
    survey = pd.DataFrame(surveys)
    eligible = survey[survey.rules >= 5]
    if eligible.empty:
        raise ValueError("No surveyed configuration has at least 5 rules; review documented scope and thresholds.")
    best = eligible.sort_values(["validation_recall_at_k", "validation_precision_at_k", "rules", "key"], ascending=[False, False, True, True]).iloc[0]
    selected = candidates[best.key]
    encoder = TransactionEncoder()
    encoded = encoder.fit(transactions).transform(transactions)
    boolean_frame = pd.DataFrame(encoded, columns=encoder.columns_)
    started = perf_counter()
    reference = fpgrowth(boolean_frame, min_support=selected["support"], use_colnames=True, max_len=settings["rule_max_length"])
    reference_counts = {tuple(sorted(map(int, row.itemsets))): int(round(row.support * len(transactions))) for row in reference.itertuples()}
    if reference_counts != selected["counts"]:
        raise ValueError("Apriori frequent itemsets/counts differ from mlxtend FP-growth on identical input")
    selection = {"support": selected["support"], "confidence": selected["confidence"], "min_lift": settings["min_lift"],
                 "movie_cap": settings["rule_movie_cap"], "retained_movies": len(retained), "transactions": len(transactions),
                 "empty_baskets": sum(not value for value in transactions), "rules": len(selected["rules"]),
                 "frequent_itemsets": len(selected["counts"]), "max_length": settings["rule_max_length"],
                 "retained_positive_interactions": int(liked.movie_id.isin(retained).sum()), "all_train_positive_interactions": len(liked),
                 "library_match": True, "library_reference": "mlxtend.fpgrowth; same baskets, denominator and max length",
                 "library_seconds": perf_counter() - started, "selection_metric": "validation_recall_at_k; tie precision, fewer rules",
                 "ranking": "confidence * log2(lift) * sqrt(support); max supporting-rule score per movie",
                 "fit_scope": "train_only", "catalog_movies": len(catalog)}
    table(survey, "rule_threshold_survey")
    table(pd.DataFrame(selected["levels"]), "apriori_levels")
    title_lookup = movies.set_index("movie_id").title.to_dict()
    rule_rows = [{**rule, "antecedent_titles": " + ".join(title_lookup[item] for item in rule["antecedent"]),
                  "consequent_titles": " + ".join(title_lookup[item] for item in rule["consequent"])} for rule in selected["rules"]]
    table(pd.DataFrame(rule_rows), "association_rules")
    write_json(ART / "rules.json", {"selection": selection, "rules": selected["rules"], "popularity": popularity, "catalog": catalog})
    write_json(ART / "rule_selection.json", selection)
    histories = []
    all_seen = train.groupby("user_id").movie_id.agg(list)
    for user, values in all_seen.items():
        histories.append({"user_id": int(user), "seen": list(map(int, values)), "liked": sorted(map(int, baskets.loc[user]))})
    write_json(ART / "histories.json", {"scope": "train_only", "users": histories})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for confidence, group in survey.groupby("min_confidence"):
        axes[0].plot(group.min_support, group.rules, marker="o", label=f"confidence={confidence}")
        axes[1].plot(group.min_support, group.validation_recall_at_k, marker="o", label=f"confidence={confidence}")
    axes[0].set(xlabel="Min support", ylabel="Số luật", title=f"Cấu hình chọn tạo {len(rule_rows):,} luật")
    axes[1].set(xlabel="Min support", ylabel="Validation Recall@10", title="Chọn ngưỡng bằng validation, chưa dùng test")
    axes[0].legend(); axes[1].legend()
    figure(fig, "09_rule_threshold_survey")
    frame = pd.DataFrame(selected["rules"])
    fig, ax = plt.subplots(figsize=(8, 5))
    points = ax.scatter(frame.support, frame.confidence, c=frame.lift, s=12, alpha=.6, cmap="viridis")
    fig.colorbar(points, ax=ax, label="Lift")
    ax.set(xlabel="Support", ylabel="Confidence", title=f"{len(frame):,} luật vượt ngưỡng lift {settings['min_lift']}")
    figure(fig, "10_rule_quality")
    return selection


def preview_support(config, support):
    """Safe live demo: never overwrite selected production rules or held-out results."""
    train = pd.read_parquet(PROCESSED / "train.parquet")
    liked = train[train.rating >= 4]
    retained = set(map(int, liked.groupby("movie_id").size().sort_values(ascending=False, kind="stable").head(config["pipeline"]["rule_movie_cap"]).index))
    baskets = liked.groupby("user_id").movie_id.agg(set).reindex(sorted(train.user_id.unique()))
    transactions = [sorted(set(map(int, value)).intersection(retained)) if isinstance(value, set) else [] for value in baskets]
    counts, levels = apriori(transactions, support, config["pipeline"]["rule_max_length"])
    confidence = json.loads((ART / "rule_selection.json").read_text(encoding="utf-8"))["confidence"]
    rules = generate_rules(counts, len(transactions), confidence, config["pipeline"]["min_lift"])
    output = {"demo_only": True, "min_support": support, "min_confidence": confidence, "transactions": len(transactions),
              "frequent_itemsets": len(counts), "rules": len(rules), "levels": levels,
              "note": "Production artifacts and test evaluation were not changed."}
    write_json(ART / f"demo_support_{support}.json", output)
    table(pd.DataFrame(levels), f"demo_support_{support}_levels")
    log(json.dumps(output, ensure_ascii=False))
    return output
