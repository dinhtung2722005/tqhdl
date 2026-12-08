"""From-scratch Apriori reference implementation; AI-assisted authorship is disclosed."""
from itertools import combinations
from math import ceil
from time import perf_counter
import numpy as np
import pandas as pd


def apriori(transactions, min_support=.06, max_length=3):
    if not 0 < min_support <= 1 or max_length < 1:
        raise ValueError("Require 0 < min_support <= 1 and positive max_length.")
    n = len(transactions)
    if not n:
        return {}, []
    started = perf_counter()
    vertical = {}
    for position, basket in enumerate(transactions):
        for item in set(basket):
            vertical[item] = vertical.get(item, 0) | (1 << position)
    minimum = ceil(min_support * n - 1e-10)
    current = {(item,): bits for item, bits in sorted(vertical.items()) if bits.bit_count() >= minimum}
    counts = {items: bits.bit_count() for items, bits in current.items()}
    levels = [{"length": 1, "candidates": len(vertical), "frequent": len(current), "seconds": perf_counter() - started}]
    for size in range(2, max_length + 1):
        started = perf_counter()
        keys = sorted(current)
        previous = set(keys)
        following, candidates = {}, 0
        for i, left in enumerate(keys):
            for right in keys[i + 1:]:
                if left[:-1] != right[:-1]:
                    if right[:-1] > left[:-1]:
                        break
                    continue
                candidate = left + (right[-1],)
                if not all(tuple(subset) in previous for subset in combinations(candidate, size - 1)):
                    continue
                candidates += 1
                bits = current[left] & current[right]
                count = bits.bit_count()
                if count >= minimum:
                    following[candidate] = bits
                    counts[candidate] = count
        levels.append({"length": size, "candidates": candidates, "frequent": len(following), "seconds": perf_counter() - started})
        current = following
        if not current:
            break
    return counts, levels


def rule_measures(joint, antecedent, consequent, n):
    if not (0 < joint <= min(antecedent, consequent) and max(antecedent, consequent) <= n):
        raise ValueError("Counts must satisfy 0 < joint <= min(a,b) <= n.")
    confidence = joint / antecedent
    return {"support": joint / n, "confidence": confidence, "lift": confidence / (consequent / n),
            "kulczynski": .5 * (joint / antecedent + joint / consequent),
            "ir": abs(antecedent - consequent) / (antecedent + consequent - joint)}


def generate_rules(counts, n, min_confidence=.45, min_lift=1.05):
    rows = []
    for items, count in counts.items():
        if len(items) < 2:
            continue
        for size in range(1, len(items)):
            for left in combinations(items, size):
                right = tuple(item for item in items if item not in left)
                measures = rule_measures(count, counts[left], counts[right], n)
                if measures["confidence"] >= min_confidence and measures["lift"] >= min_lift:
                    rows.append({"antecedent": list(left), "consequent": list(right), "joint_count": count,
                                 "antecedent_count": counts[left], "consequent_count": counts[right], **measures})
    return sorted(rows, key=lambda row: (-row["lift"], -row["confidence"], row["antecedent"], row["consequent"]))
