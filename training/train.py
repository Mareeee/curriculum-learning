import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

from .encoding import decode_answer
from .mlp import MLP


def pick_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def exact_match(model, x, y):
    model.eval()
    with torch.no_grad():
        predicted = model(x).argmax(dim=2)
    model.train()
    return (predicted == y).all(dim=1).cpu().numpy()


def evaluate(model, data):
    train_accuracy = exact_match(model, data.train_x[:2000], data.train_y[:2000]).mean()
    holdout_correct = exact_match(model, data.holdout_x, data.holdout_y)
    per_type = pd.Series(holdout_correct.astype(float)).groupby(data.holdout_types).mean()
    tatsuoka = exact_match(model, data.tatsuoka_x, data.tatsuoka_y).astype(int)
    return per_type, tatsuoka, train_accuracy


def train_network(data, seed, total_steps, eval_steps, batch_size=128, learning_rate=1e-3, hidden_size=256, hidden_layers=2, return_model=False):
    device = data.train_x.device
    torch.manual_seed(seed)
    model = MLP(hidden_size, hidden_layers).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    generator = torch.Generator(device=device)
    generator.manual_seed(seed)

    snapshots = []
    started = time.time()
    for step in range(1, total_steps + 1):
        batch = torch.randint(0, len(data.train_x), (batch_size,), generator=generator, device=device)
        logits = model(data.train_x[batch])
        loss = F.cross_entropy(logits.reshape(-1, 10), data.train_y[batch].reshape(-1))
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if step in eval_steps:
            per_type, tatsuoka, train_accuracy = evaluate(model, data)
            snapshots.append({
                "step": step,
                "loss": loss.item(),
                "seconds": time.time() - started,
                "per_type": per_type,
                "tatsuoka": tatsuoka,
                "train_accuracy": train_accuracy,
            })

    if return_model:
        return snapshots, model
    return snapshots


def train_until_random_stop(data, seed, min_steps, max_steps, **train_kwargs):
    stop_step = int(np.random.default_rng(seed).integers(min_steps, max_steps + 1))
    snapshots = train_network(data, seed, stop_step, [stop_step], **train_kwargs)
    return snapshots[-1]


def train_network_population(data, count, min_steps, max_steps, **train_kwargs):
    rows = []
    stop_steps = []
    for seed in range(count):
        snapshot = train_until_random_stop(data, seed, min_steps, max_steps, **train_kwargs)
        rows.append(snapshot["tatsuoka"])
        stop_steps.append(snapshot["step"])
    matrix = pd.DataFrame(rows, columns=list(range(1, len(data.tatsuoka_expressions) + 1)))
    matrix.index = [f"net_{seed}" for seed in range(count)]
    return matrix, stop_steps


def tatsuoka_table(snapshots):
    table = pd.DataFrame(
        [snapshot["tatsuoka"] for snapshot in snapshots],
        index=[snapshot["step"] for snapshot in snapshots],
        columns=[f"item_{number}" for number in range(1, 21)],
    )
    table.index.name = "step"
    return table


def per_type_table(snapshots):
    table = pd.DataFrame(
        [snapshot["per_type"] for snapshot in snapshots],
        index=[snapshot["step"] for snapshot in snapshots],
    )
    table.index.name = "step"
    return table


def predict_text(model, x):
    model.eval()
    with torch.no_grad():
        predicted = model(x).argmax(dim=2).cpu().numpy()
    model.train()
    return [decode_answer(row) for row in predicted]
