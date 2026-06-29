import math


def precision_at_k(predicted, actual, k=10):
    predicted = predicted[:k]
    if k <= 0:
        return 0.0
    return len(set(predicted) & set(actual)) / k


def recall_at_k(predicted, actual, k=10):
    predicted = predicted[:k]
    if not actual:
        return 0.0
    return len(set(predicted) & set(actual)) / len(actual)


def average_precision_at_k(predicted, actual, k=10):
    actual_set = set(actual)
    if not actual_set:
        return 0.0
    hits = 0
    score = 0.0
    for rank, item in enumerate(predicted[:k], start=1):
        if item in actual_set:
            hits += 1
            score += hits / rank
    return score / min(len(actual_set), k)


def ndcg_at_k(predicted, actual, k=10):
    actual_set = set(actual)
    dcg = 0.0
    for rank, item in enumerate(predicted[:k], start=1):
        if item in actual_set:
            dcg += 1 / math.log2(rank + 1)
    ideal_hits = min(len(actual_set), k)
    ideal_dcg = sum(1 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return dcg / ideal_dcg if ideal_dcg else 0.0
