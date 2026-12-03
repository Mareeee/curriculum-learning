from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch

from .encoding import encode_answers, encode_expressions, parse_expression


@dataclass
class Data:
    train_x: torch.Tensor
    train_y: torch.Tensor
    holdout_x: torch.Tensor
    holdout_y: torch.Tensor
    holdout_types: np.ndarray
    holdout_expressions: list
    holdout_answers: list
    tatsuoka_x: torch.Tensor
    tatsuoka_y: torch.Tensor
    tatsuoka_expressions: list
    tatsuoka_answers: list


def to_tensor(array, device):
    return torch.from_numpy(array).to(device)


def load_data(tasks_path, items_path, device, max_number=None, holdout_fraction=0.1, seed=0):
    tasks = pd.read_csv(tasks_path, dtype=str, keep_default_na=False)
    items = pd.read_csv(items_path, dtype=str, keep_default_na=False)
    items = items.sort_values("item", key=lambda column: column.astype(int))

    if max_number is not None:
        biggest = np.array([max(parse_expression(expression)) for expression in tasks["expression"]])
        tasks = tasks[biggest <= max_number].reset_index(drop=True)

    x = encode_expressions(tasks["expression"])
    y = encode_answers(tasks["answer"])
    types = tasks["type"].to_numpy()

    order = np.random.default_rng(seed).permutation(len(tasks))
    holdout_count = int(len(tasks) * holdout_fraction)
    holdout = order[:holdout_count]
    train = order[holdout_count:]

    return Data(
        train_x=to_tensor(x[train], device),
        train_y=to_tensor(y[train], device),
        holdout_x=to_tensor(x[holdout], device),
        holdout_y=to_tensor(y[holdout], device),
        holdout_types=types[holdout],
        holdout_expressions=list(tasks["expression"].to_numpy()[holdout]),
        holdout_answers=list(tasks["answer"].to_numpy()[holdout]),
        tatsuoka_x=to_tensor(encode_expressions(items["expression"]), device),
        tatsuoka_y=to_tensor(encode_answers(items["answer"]), device),
        tatsuoka_expressions=list(items["expression"]),
        tatsuoka_answers=list(items["answer"]),
    )
