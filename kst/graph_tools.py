import matplotlib.pyplot as plt


def merge_equivalent_items(pairs, items):
    groups = []
    used = set()
    for item in items:
        if item in used:
            continue
        group = [item]
        for other in items:
            if other != item and (item, other) in pairs and (other, item) in pairs:
                group.append(other)
        used.update(group)
        groups.append(tuple(sorted(group)))
    return groups


def pairs_between_groups(pairs, groups):
    group_pairs = set()
    for first in groups:
        for second in groups:
            if first != second and (first[0], second[0]) in pairs:
                group_pairs.add((first, second))
    return group_pairs


def remove_shortcuts(group_pairs, groups):
    kept = set()
    for first, second in group_pairs:
        has_middle = any((first, m) in group_pairs and (m, second) in group_pairs for m in groups)
        if not has_middle:
            kept.add((first, second))
    return kept


def compute_levels(groups, cover_pairs):
    levels = {group: 0 for group in groups}
    changed = True
    while changed:
        changed = False
        for first, second in cover_pairs:
            if levels[second] < levels[first] + 1:
                levels[second] = levels[first] + 1
                changed = True
    return levels


def graph_from_pairs(pairs, items):
    groups = merge_equivalent_items(pairs, items)
    group_pairs = pairs_between_groups(pairs, groups)
    cover_pairs = remove_shortcuts(group_pairs, groups)
    return groups, cover_pairs


def order_levels(members_by_level, cover_pairs):
    x_of = {}
    ordered = {}
    for level in sorted(members_by_level):
        members = members_by_level[level]
        if level == 0:
            members = sorted(members)
        else:
            def average_x(group):
                below = [x_of[first] for first, second in cover_pairs if second == group and first in x_of]
                return sum(below) / len(below) if below else 0
            members = sorted(members, key=average_x)
        for index, group in enumerate(members):
            x_of[group] = index - (len(members) - 1) / 2
        ordered[level] = members
    return ordered, x_of


def draw_graph(groups, cover_pairs, title):
    levels = compute_levels(groups, cover_pairs)
    members_by_level = {}
    for group in groups:
        members_by_level.setdefault(levels[group], []).append(group)

    ordered, x_of = order_levels(members_by_level, cover_pairs)
    positions = {group: (x_of[group], levels[group]) for group in groups}

    widest = max(len(members) for members in members_by_level.values())
    n_levels = len(members_by_level)
    fig, ax = plt.subplots(figsize=(max(6, widest * 1.6), max(4, n_levels * 1.3)))
    for first, second in cover_pairs:
        skipped_levels = levels[second] - levels[first] - 1
        bend = 0.25 if positions[second][0] >= positions[first][0] else -0.25
        curve = f"arc3,rad={bend}" if skipped_levels > 0 else "arc3,rad=0"
        ax.annotate("", xy=positions[second], xytext=positions[first], zorder=1,
                    arrowprops=dict(arrowstyle="-", color="gray", linewidth=1.2, connectionstyle=curve))
    for group, (x, y) in positions.items():
        ax.text(x, y, ",".join(map(str, group)), ha="center", va="center", fontsize=10, zorder=2,
                bbox=dict(boxstyle="round", facecolor="#eff6ff", edgecolor="#3b82f6"))
    ax.set_xlim(-widest / 2 - 0.5, widest / 2 + 0.5)
    ax.set_ylim(-0.6, n_levels - 0.4)
    ax.set_title(title)
    ax.axis("off")
    plt.show()
