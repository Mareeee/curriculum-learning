from collections import Counter

from kst.graph_tools import merge_equivalent_items, pairs_between_groups


def knowledge_states(pairs, items):
    groups = merge_equivalent_items(pairs, items)
    group_pairs = pairs_between_groups(pairs, groups)
    mask = {group: sum(1 << (item - 1) for item in group) for group in groups}
    needed = {group: sum(mask[first] for first, second in group_pairs if second == group) for group in groups}
    states = {0}
    frontier = [0]
    while frontier:
        new_frontier = []
        for state in frontier:
            for group in groups:
                if state & mask[group] == 0 and state & needed[group] == needed[group]:
                    bigger = state | mask[group]
                    if bigger not in states:
                        states.add(bigger)
                        new_frontier.append(bigger)
        frontier = new_frontier
    return states


def discrepancy_index(answers, states):
    patterns = Counter(sum(value << index for index, value in enumerate(row)) for row in answers)
    total = 0
    for pattern, count in patterns.items():
        total += count * min(bin(pattern ^ state).count("1") for state in states)
    return total / len(answers)


def candidate_fit(candidates, answers, items, max_states=5000):
    rows = []
    for index in range(len(candidates) - 1, -1, -1):
        states = knowledge_states(candidates[index], items)
        if len(states) > max_states:
            break
        rows.append((index, len(candidates[index]), len(states), discrepancy_index(answers, states)))
    return rows[::-1]


def choose_candidate(rows, max_di):
    for index, pairs, states, di in reversed(rows):
        if di <= max_di:
            return index
    return rows[0][0]
