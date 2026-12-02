import time

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

from .data import sampling_probabilities
from .encoding import OUTPUT_CHARS, decode_answer
from .mlp import MLP


def pick_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def exact_match(model, x, y):
    model.eval()
    with torch.no_grad():
        predicted = model(x).argmax(dim=2)
    model.train()
    return (predicted == y).all(dim=1).cpu().numpy()


def evaluate(model, tensors, data):
    train_accuracy = exact_match(model, tensors["probe_x"], tensors["probe_y"]).mean()
    holdout_correct = exact_match(model, tensors["holdout_x"], tensors["holdout_y"])
    per_type = pd.Series(holdout_correct.astype(float)).groupby(pd.Series(data.holdout_types)).mean()
    tatsuoka_solved = exact_match(model, tensors["tatsuoka_x"], tensors["tatsuoka_y"]).astype(int)
    return per_type, tatsuoka_solved, train_accuracy


def make_tensors(data, device):
    names = ["train_x", "train_y", "holdout_x", "holdout_y", "tatsuoka_x", "tatsuoka_y"]
    tensors = {name: torch.from_numpy(getattr(data, name)).to(device) for name in names}
    probe_indices = np.random.default_rng(0).choice(len(data.train_x), size=min(2000, len(data.train_x)), replace=False)
    tensors["probe_x"] = tensors["train_x"][torch.from_numpy(probe_indices).to(device)]
    tensors["probe_y"] = tensors["train_y"][torch.from_numpy(probe_indices).to(device)]
    return tensors


def train_network(
    data,
    seed,
    total_steps,
    eval_steps,
    sampling_mode="by_type",
    batch_size=128,
    learning_rate=1e-3,
    hidden_size=256,
    hidden_layers=2,
    device=None,
    stop_when_converged=False,
    target_accuracy=0.99,
    patience=3,
    return_model=False,
):
    device = device or pick_device()
    torch.manual_seed(seed)
    model = MLP(hidden_size, hidden_layers).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    tensors = make_tensors(data, device)

    probabilities = torch.from_numpy(sampling_probabilities(data.train_types, sampling_mode)).float().to(device)
    generator = torch.Generator(device=device)
    generator.manual_seed(seed)

    eval_steps = set(eval_steps)
    snapshots = []
    best_accuracy = -1.0
    evals_without_improvement = 0
    started = time.time()

    for step in range(1, total_steps + 1):
        batch = torch.multinomial(probabilities, batch_size, replacement=True, generator=generator)
        logits = model(tensors["train_x"][batch])
        targets = tensors["train_y"][batch]
        loss = F.cross_entropy(logits.reshape(-1, len(OUTPUT_CHARS)), targets.reshape(-1))
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if step in eval_steps:
            per_type, tatsuoka_solved, train_accuracy = evaluate(model, tensors, data)
            snapshots.append(
                {
                    "step": step,
                    "loss": loss.item(),
                    "seconds": time.time() - started,
                    "per_type": per_type,
                    "tatsuoka": tatsuoka_solved,
                    "train_accuracy": train_accuracy,
                }
            )
            if stop_when_converged:
                mean_accuracy = per_type.mean()
                if mean_accuracy >= target_accuracy:
                    break
                if mean_accuracy > best_accuracy + 0.001:
                    best_accuracy = mean_accuracy
                    evals_without_improvement = 0
                else:
                    evals_without_improvement += 1
                    if evals_without_improvement >= patience:
                        break

    if return_model:
        return snapshots, model
    return snapshots


def train_until_random_stop(data, seed, min_steps, max_steps, **train_kwargs):
    rng = np.random.default_rng(seed)
    stop_step = int(rng.integers(min_steps, max_steps + 1))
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


def tatsuoka_table(snapshots, data):
    table = pd.DataFrame(
        [snapshot["tatsuoka"] for snapshot in snapshots],
        index=[snapshot["step"] for snapshot in snapshots],
        columns=[f"item_{number}" for number in range(1, len(data.tatsuoka_expressions) + 1)],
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


def predict_text(model, expressions_encoded, device):
    x = torch.from_numpy(expressions_encoded).to(device)
    model.eval()
    with torch.no_grad():
        predicted = model(x).argmax(dim=2).cpu().numpy()
    model.train()
    return [decode_answer(row) for row in predicted]
