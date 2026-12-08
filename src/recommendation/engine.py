"""Rule-based recommendations with exclusion, deterministic ranking and fallback."""
from itertools import combinations
import math


class RuleRecommender:
    def __init__(self, rules, popularity, catalog):
        self.index = {}
        self.items = set()
        for rule in rules:
            key = tuple(sorted(rule["antecedent"]))
            self.index.setdefault(key, []).append(rule)
            self.items.update(key)
        self.max_left = max(map(len, self.index), default=0)
        self.popularity = list(popularity)
        self.catalog = set(catalog)

    def recommend(self, liked, seen, k=10, allowed=None, strategy="rules"):
        seen = set(seen)
        allowed = self.catalog if allowed is None else self.catalog.intersection(allowed)
        scored = {}
        if strategy == "rules":
            candidates = sorted(set(liked).intersection(self.items))
            for length in range(1, self.max_left + 1):
                for key in combinations(candidates, length):
                    for rule in self.index.get(key, []):
                        score = rule["confidence"] * math.log2(max(rule["lift"], 1.)) * math.sqrt(rule["support"])
                        for movie in rule["consequent"]:
                            if movie in seen or movie not in allowed:
                                continue
                            if movie not in scored or score > scored[movie][0]:
                                scored[movie] = (score, rule)
        output = [{"movie_id": movie, "score": score, "method": "rule", "rule": rule}
                  for movie, (score, rule) in sorted(scored.items(), key=lambda item: (-item[1][0], item[0]))[:k]]
        chosen = {row["movie_id"] for row in output}
        for movie in self.popularity:
            if len(output) >= k:
                break
            if movie in allowed and movie not in seen and movie not in chosen:
                output.append({"movie_id": movie, "score": 0., "method": "popularity", "rule": None})
                chosen.add(movie)
        return output


def evaluate_recommendations(engine, history, future, k=10):
    seen = history.groupby("user_id").movie_id.agg(set).to_dict()
    likes = history[history.rating >= 4].groupby("user_id").movie_id.agg(set).to_dict()
    future_likes = future[future.rating >= 4].groupby("user_id").movie_id.agg(set).to_dict()
    rows = []
    for strategy in ["rules", "popularity"]:
        precisions, recalls, users_without_relevant = [], [], 0
        recommended = set()
        rule_slots, total_slots, cold_users = 0, 0, 0
        relevant_total, outside_catalog = 0, 0
        for user in sorted(future.user_id.unique()):
            actual = future_likes.get(user, set()) - seen.get(user, set())
            outside_catalog += len(actual - engine.catalog)
            relevant = actual.intersection(engine.catalog)
            if not relevant:
                users_without_relevant += 1
                continue
            cold_users += int(user not in seen)
            relevant_total += len(relevant)
            output = engine.recommend(likes.get(user, set()), seen.get(user, set()), k=k, strategy=strategy)
            ids = {item["movie_id"] for item in output}
            hits = len(ids.intersection(relevant))
            precisions.append(hits / k)
            recalls.append(hits / len(relevant))
            recommended.update(ids)
            rule_slots += sum(item["method"] == "rule" for item in output)
            total_slots += len(output)
        rows.append({"strategy": strategy, "k": k, "eligible_users": len(recalls),
                     "users_without_relevant": users_without_relevant, "cold_users": cold_users,
                     "outside_catalog_positives": outside_catalog, "relevant_positives": relevant_total,
                     "precision_at_k": sum(precisions) / len(precisions) if precisions else 0.,
                     "recall_at_k": sum(recalls) / len(recalls) if recalls else 0.,
                     "catalog_coverage": len(recommended) / len(engine.catalog),
                     "rule_slot_fraction": rule_slots / total_slots if total_slots else 0.})
    return rows
