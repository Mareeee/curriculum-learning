from dataclasses import dataclass

import numpy as np
import pandas as pd

from .encoding import encode_answers, encode_expressions


@dataclass
class PilotData:
    train_x: np.ndarray
    train_y: np.ndarray
    train_types: np.ndarray
    holdout_x: np.ndarray
    holdout_y: np.ndarray
    holdout_types: np.ndarray
    tatsuoka_x: np.ndarray
    tatsuoka_y: np.ndarray
    tatsuoka_expressions: list
    tatsuoka_answers: list


def split_indices_by_type(types, holdout_fraction, seed):
    rng = np.random.default_rng(seed)
    train_indices = []
    holdout_indices = []
    for task_type in sorted(set(types)):
        indices = np.where(types == task_type)[0]
        rng.shuffle(indices)
        holdout_count = max(1, int(len(indices) * holdout_fraction))
        holdout_indices.extend(indices[:holdout_count])
        train_indices.extend(indices[holdout_count:])
    return np.array(sorted(train_indices)), np.array(sorted(holdout_indices))


def load_pilot_data(tasks_path, items_path, holdout_fraction=0.1, seed=0):
    tasks = pd.read_csv(tasks_path, dtype=str, keep_default_na=False)
    items = pd.read_csv(items_path, dtype=str, keep_default_na=False)
    items = items.sort_values("item", key=lambda column: column.astype(int))

    types = tasks["type"].to_numpy()
    train_indices, holdout_indices = split_indices_by_type(types, holdout_fraction, seed)

    x = encode_expressions(tasks["expression"])
    y = encode_answers(tasks["answer"])

    return PilotData(
        train_x=x[train_indices],
        train_y=y[train_indices],
        train_types=types[train_indices],
        holdout_x=x[holdout_indices],
        holdout_y=y[holdout_indices],
        holdout_types=types[holdout_indices],
        tatsuoka_x=encode_expressions(items["expression"]),
        tatsuoka_y=encode_answers(items["answer"]),
        tatsuoka_expressions=list(items["expression"]),
        tatsuoka_answers=list(items["answer"]),
    )


def sampling_probabilities(types, mode):
    count = len(types)
    if mode == "by_task":
        return np.full(count, 1.0 / count)
    if mode == "by_type":
        type_counts = pd.Series(types).value_counts()
        weights = np.array([1.0 / type_counts[task_type] for task_type in types])
        return weights / weights.sum()
    raise ValueError(f"unknown sampling mode: {mode}")
