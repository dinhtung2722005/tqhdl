"""Check leakage boundaries and from-scratch algorithms against independent references."""
import numpy as np
import pandas as pd
import pytest
from scipy import sparse
from sklearn.naive_bayes import BernoulliNB
from mlxtend.frequent_patterns import apriori as library_apriori
from mlxtend.preprocessing import TransactionEncoder

from src.features.history import history_features
from src.data.preparation import temporal_split
from src.association.apriori import apriori, rule_measures
from src.classification.naive_bayes import BernoulliNBReference
from src.recommendation.engine import RuleRecommender


def test_same_timestamp_and_own_rating_do_not_enter_training_history():
    frame = pd.DataFrame({"user_id": [1, 1, 1, 1], "timestamp": [10, 20, 20, 30], "rating": [2, 5, 1, 4]})
    result = history_features(frame, "user_id", "user")
    assert list(result.user_mean) == [3.5, 2., 2., 8 / 3]
    assert result.user_log_count.iloc[1] == np.log(2)
    changed = frame.copy()
    changed.loc[3, "rating"] = 1
    pd.testing.assert_frame_equal(result, history_features(changed, "user_id", "user"))


def test_future_append_does_not_change_existing_history():
    first = pd.DataFrame({"user_id": [1, 1], "timestamp": [10, 20], "rating": [2, 5]})
    extra = pd.DataFrame({"user_id": [1], "timestamp": [30], "rating": [1]})
    extended = pd.concat([first, extra], ignore_index=True)
    pd.testing.assert_frame_equal(history_features(first, "user_id", "user"), history_features(extended, "user_id", "user").iloc[:2])


def test_validation_history_is_frozen_and_cold_user_has_fixed_prior():
    train = pd.DataFrame({"user_id": [1], "timestamp": [10], "rating": [2]})
    future = pd.DataFrame({"user_id": [1, 2], "timestamp": [20, 20], "rating": [5, 1]})
    result = history_features(future, "user_id", "user", train)
    assert list(result.user_mean) == [2., 3.5]
    future.rating = [1, 5]
    pd.testing.assert_frame_equal(result, history_features(future, "user_id", "user", train))


def test_temporal_split_never_splits_timestamp_groups():
    data = pd.DataFrame({"timestamp": np.repeat(np.arange(10), 4), "user_id": np.arange(40), "movie_id": 1, "rating": 4})
    splits, _ = temporal_split(data)
    assert sum(map(len, splits.values())) == len(data)
    assert splits["train"].timestamp.max() < splits["validation"].timestamp.min()
    assert splits["validation"].timestamp.max() < splits["test"].timestamp.min()


@pytest.mark.parametrize("support", [.2, .4, 1.])
def test_custom_apriori_including_empty_baskets_matches_library(support):
    transactions = [[1, 1, 2, 3], [1, 2], [2, 3], [], [1, 2, 3]]
    counts, _ = apriori(transactions, support, max_length=3)
    encoder = TransactionEncoder()
    frame = pd.DataFrame(encoder.fit(transactions).transform(transactions), columns=encoder.columns_)
    reference = library_apriori(frame, min_support=support, use_colnames=True, max_len=3)
    expected = {tuple(sorted(row.itemsets)): int(round(row.support * len(transactions))) for row in reference.itertuples()}
    assert counts == expected


def test_rule_measures_match_hand_counts():
    result = rule_measures(160, 200, 500, 1000)
    assert result == pytest.approx({"support": .16, "confidence": .8, "lift": 1.6, "kulczynski": .56, "ir": 300 / 540})
    with pytest.raises(ValueError):
        rule_measures(1, 20, 5, 10)


def test_nb_reference_matches_library_and_preserves_class_order():
    X = sparse.csr_matrix([[1, 0, 1], [0, 1, 0], [1, 1, 1], [0, 0, 0]], dtype=float)
    y = np.array([1, 0, 1, 0])
    custom = BernoulliNBReference(alpha=.5).fit(X, y)
    reference = BernoulliNB(alpha=.5, binarize=None).fit(X, y)
    np.testing.assert_allclose(custom.predict_proba(X), reference.predict_proba(X), atol=1e-12)
    np.testing.assert_array_equal(custom.predict(X), reference.predict(X))
    with pytest.raises(ValueError):
        custom.predict_proba([[.5, 0, 1]])


def test_recommendation_excludes_seen_and_requires_entire_antecedent():
    rule = {"antecedent": [1, 2], "consequent": [3], "confidence": .8, "lift": 2., "support": .2}
    engine = RuleRecommender([rule], [4, 3, 2, 1], [1, 2, 3, 4])
    assert engine.recommend([1], [1, 2], k=1)[0]["method"] == "popularity"
    assert engine.recommend([1, 2], [1, 2], k=1)[0]["movie_id"] == 3
    assert [row["movie_id"] for row in engine.recommend([1, 2], [1, 2, 3], k=3)] == [4]
