"""From-scratch Bernoulli NB reference; authorship disclosed in AI_USAGE.md."""
import numpy as np
from scipy import sparse
from scipy.special import logsumexp


class BernoulliNBReference:
    def __init__(self, alpha=1.):
        if alpha <= 0:
            raise ValueError("alpha must be positive")
        self.alpha = alpha

    def fit(self, X, y):
        X = sparse.csr_matrix(X, dtype=float)
        if np.any((X.data != 0) & (X.data != 1)):
            raise ValueError("Bernoulli features must be binary")
        self.classes_, counts = np.unique(y, return_counts=True)
        self.class_log_prior_ = np.log(counts / counts.sum())
        feature_counts = np.vstack([np.asarray(X[np.asarray(y) == label].sum(axis=0)).ravel() for label in self.classes_])
        probability = (feature_counts + self.alpha) / (counts[:, None] + 2 * self.alpha)
        self.feature_log_prob_ = np.log(probability)
        self.negative_log_prob_ = np.log1p(-probability)
        return self

    def predict_proba(self, X):
        X = sparse.csr_matrix(X, dtype=float)
        if np.any((X.data != 0) & (X.data != 1)):
            raise ValueError("Bernoulli features must be binary")
        joint = np.asarray(X @ (self.feature_log_prob_ - self.negative_log_prob_).T)
        joint += self.negative_log_prob_.sum(axis=1) + self.class_log_prior_
        return np.exp(joint - logsumexp(joint, axis=1, keepdims=True))

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]
