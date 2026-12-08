"""One final held-out evaluation after decisions are frozen on train/validation."""
import hashlib
import json
import gc
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score, roc_auc_score, confusion_matrix, roc_curve, precision_recall_curve, average_precision_score

from src.runtime import ART, PROCESSED, setup, table, figure, plt, log
from src.project import ROOT, write_json
from src.recommendation.engine import RuleRecommender, evaluate_recommendations


def evaluate_final(config):
    setup()
    classifier = json.loads((ART / "classifier_selection.json").read_text(encoding="utf-8"))
    rules = json.loads((ART / "rules.json").read_text(encoding="utf-8"))
    cluster = json.loads((ART / "cluster_selection.json").read_text(encoding="utf-8"))
    preparation = json.loads((ART / "preparation.json").read_text(encoding="utf-8"))
    frozen = {"config": config["pipeline"], "source_sha256": preparation["source_sha256"], "cutoffs": preparation["cutoffs"],
              "classifier": {key: classifier[key] for key in ["selected_model", "parameters", "thresholds"]},
              "rules": {key: rules["selection"][key] for key in ["support", "confidence", "min_lift", "movie_cap", "max_length"]},
              "clusters": {key: cluster[key] for key in ["algorithm", "k"]}}
    fingerprint = hashlib.sha256(json.dumps(frozen, sort_keys=True).encode()).hexdigest()
    evaluation_path = ART / "evaluation.json"
    if evaluation_path.exists():
        previous = json.loads(evaluation_path.read_text(encoding="utf-8"))
        if previous["selection_fingerprint"] != fingerprint:
            raise ValueError("Selections changed after a held-out evaluation. Preserve the previous experiment and document a new evaluation protocol instead of silently retuning on test.")
        log("Using recorded final evaluation; frozen selection is unchanged.")
        return previous
    write_json(ART / "frozen_selection.json", {"selection_fingerprint": fingerprint, **frozen})
    train = pd.read_parquet(PROCESSED / "train.parquet")
    test = pd.read_parquet(PROCESSED / "test.parquet")
    bundle = joblib.load(ART / "classifiers.joblib")
    continuous, binary = bundle["builder"].transform(test)
    target = test.rating.ge(4).to_numpy()
    scores, classifications = {}, []
    for name, model in bundle["models"].items():
        probability = model.predict_proba(binary if name == "bernoulli_nb" else continuous)[:, 1]
        predicted = probability >= classifier["thresholds"][name]
        scores[name] = probability
        classifications.append({"model": name, "threshold": classifier["thresholds"][name],
                                "accuracy": accuracy_score(target, predicted), "precision": precision_score(target, predicted, zero_division=0),
                                "recall": recall_score(target, predicted, zero_division=0), "f1": f1_score(target, predicted, zero_division=0),
                                "roc_auc": roc_auc_score(target, probability), "average_precision": average_precision_score(target, probability)})
    selected = classifier["selected_model"]
    predicted = scores[selected] >= classifier["thresholds"][selected]
    matrix = confusion_matrix(target, predicted, labels=[False, True])
    fig, ax = plt.subplots(figsize=(6, 5))
    import seaborn as sns
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", ax=ax, xticklabels=["Không thích", "Thích"], yticklabels=["Không thích", "Thích"])
    ax.set(xlabel="Dự đoán", ylabel="Thực tế", title=f"Ma trận nhầm lẫn test — {selected}")
    figure(fig, "15_confusion_matrix")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for name, probability in scores.items():
        false_positive, true_positive, _ = roc_curve(target, probability)
        precision, recall, _ = precision_recall_curve(target, probability)
        axes[0].plot(false_positive, true_positive, label=f"{name}: {roc_auc_score(target, probability):.3f}")
        axes[1].plot(recall, precision, label=name)
    axes[0].plot([0, 1], [0, 1], linestyle="--", color="gray")
    axes[0].set(xlabel="False positive rate", ylabel="True positive rate", title="ROC trên tập kiểm thử giữ riêng")
    axes[1].set(xlabel="Recall", ylabel="Precision", title="Precision–Recall trên đánh giá quan sát")
    for ax in axes:
        ax.legend(fontsize=8)
    figure(fig, "16_roc_pr")
    error_frame = test.assign(actual_liked=target, probability=scores[selected], predicted_liked=predicted)
    errors = error_frame[error_frame.actual_liked != error_frame.predicted_liked].copy()
    table(errors.head(100), "classification_error_examples")
    known_users, known_movies = set(train.user_id), set(train.movie_id)
    error_frame["history_group"] = np.where(~test.user_id.isin(known_users), "new_user", np.where(~test.movie_id.isin(known_movies), "new_movie", "known_user_and_movie"))
    group_rows = []
    for name, group in error_frame.groupby("history_group"):
        group_rows.append({"group": name, "rows": len(group), "f1": f1_score(group.actual_liked, group.predicted_liked, zero_division=0), "error_rate": float((group.actual_liked != group.predicted_liked).mean())})
    table(pd.DataFrame(group_rows), "classification_error_groups")
    table(pd.DataFrame(classifications), "classification_test")
    np.savez_compressed(ART / "test_predictions.npz", truth=target, **scores)
    engine = RuleRecommender(rules["rules"], rules["popularity"], rules["catalog"])
    recommendations = evaluate_recommendations(engine, train, test, k=config["pipeline"]["top_k"])
    table(pd.DataFrame(recommendations), "recommendation_test")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, metric, label in zip(axes, ["precision_at_k", "recall_at_k"], ["Precision@10", "Recall@10"]):
        ax.bar([row["strategy"] for row in recommendations], [row[metric] for row in recommendations], color=["#2563eb", "#94a3b8"])
        ax.set(ylabel=label, title=f"Test {label}: luật so với phổ biến", ylim=(0, max(row[metric] for row in recommendations) * 1.2 + .001))
    figure(fig, "17_recommendation_comparison")
    coef = pd.read_csv(ROOT / "reports/tables/logistic_coefficients.csv").head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(coef.feature, coef.coefficient, color=np.where(coef.coefficient >= 0, "#2563eb", "#ea580c"))
    ax.set(xlabel="Hệ số trên biểu diễn đã chuẩn hóa", ylabel="Đặc trưng", title="15 hệ số logistic lớn nhất theo trị tuyệt đối")
    figure(fig, "18_logistic_coefficients")
    chosen_metrics = next(row for row in classifications if row["model"] == selected)
    baseline = next(row for row in classifications if row["model"] == "baseline")
    thresholds = config["pipeline"]["success_criteria"]
    gain = recommendations[0]["recall_at_k"] - recommendations[1]["recall_at_k"]
    criteria = [
        {"criterion": "Test ROC-AUC >= target", "target": thresholds["min_test_auc"], "actual": chosen_metrics["roc_auc"], "passed": bool(chosen_metrics["roc_auc"] >= thresholds["min_test_auc"])},
        {"criterion": "ROC-AUC gain over baseline", "target": thresholds["min_auc_gain_over_baseline"], "actual": chosen_metrics["roc_auc"] - baseline["roc_auc"], "passed": bool(chosen_metrics["roc_auc"] - baseline["roc_auc"] >= thresholds["min_auc_gain_over_baseline"])},
        {"criterion": "At least 5 association rules", "target": thresholds["min_rules"], "actual": len(rules["rules"]), "passed": len(rules["rules"]) >= thresholds["min_rules"]},
        {"criterion": "Positive cluster silhouette", "target": thresholds["min_silhouette"], "actual": cluster["silhouette"], "passed": cluster["silhouette"] > thresholds["min_silhouette"]},
        {"criterion": "Recall@10 exceeds popularity baseline", "target": thresholds["recommendation_recall_gain"], "actual": gain, "passed": gain > thresholds["recommendation_recall_gain"]},
    ]
    table(pd.DataFrame(criteria), "success_criteria")
    result = {"selection_fingerprint": fingerprint, "fit_scope": "train only; selections by time CV/validation; one held-out test",
              "test_rows": len(test), "classifier_selected": selected, "classification": classifications,
              "confusion_matrix": matrix.tolist(), "recommendation": recommendations, "criteria": criteria,
              "limitations": ["Observed ratings only; unrated is unknown", "Rule mining restricted to top 120 training-liked movies", "Some users/movies have no training history", "Offline relevance is incomplete", "AUC/F1 do not demonstrate causal impact"]}
    write_json(evaluation_path, result)
    write_json(ROOT / "reports/final_evaluation.json", result)
    log(f"Final test: {selected} AUC={chosen_metrics['roc_auc']:.4f}, F1={chosen_metrics['f1']:.4f}; recommendation recall gain={gain:+.4f}")
    del bundle, continuous, binary
    gc.collect()
    return result
