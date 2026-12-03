from kst.fit import candidate_fit, choose_candidate
from kst.iita import run_iita


def drop_constant_items(matrix):
    shares = matrix.mean()
    kept_items = [item for item in matrix.columns if 0 < shares[item] < 1]
    return matrix[kept_items], kept_items


def iita_pairs(answers, items, max_di):
    result = run_iita(answers)
    rows = candidate_fit(result["candidates"], answers, items)
    chosen = choose_candidate(rows, max_di)
    return result["candidates"][chosen]


def network_pairs(matrix, max_di):
    reduced, kept_items = drop_constant_items(matrix)
    if len(kept_items) < 2:
        raise ValueError("fewer than 2 items have both solved and unsolved networks")
    positions = list(range(1, len(kept_items) + 1))
    pairs = iita_pairs(reduced.values.tolist(), positions, max_di)
    return {(kept_items[first - 1], kept_items[second - 1]) for first, second in pairs}, kept_items


def restrict_pairs(pairs, items):
    items = set(items)
    return {(first, second) for first, second in pairs if first in items and second in items}


def compare_pair_sets(name_a, pairs_a, name_b, pairs_b):
    common = pairs_a & pairs_b
    union = pairs_a | pairs_b
    jaccard = len(common) / len(union) if union else 0.0
    print(f"{name_a}: {len(pairs_a)} pairs | {name_b}: {len(pairs_b)} pairs")
    print(f"in both: {len(common)} | only {name_a}: {len(pairs_a - pairs_b)} | only {name_b}: {len(pairs_b - pairs_a)}")
    print(f"Jaccard: {jaccard:.2f}")
