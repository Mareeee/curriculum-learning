import torch.nn.functional as F
from torch import nn

from .encoding import INPUT_CHARS, INPUT_LENGTH, OUTPUT_CHARS, OUTPUT_LENGTH


class MLP(nn.Module):
    def __init__(self, hidden_size=256, hidden_layers=2):
        super().__init__()
        layers = []
        in_size = INPUT_LENGTH * len(INPUT_CHARS)
        for _ in range(hidden_layers):
            layers.append(nn.Linear(in_size, hidden_size))
            layers.append(nn.ReLU())
            in_size = hidden_size
        layers.append(nn.Linear(in_size, OUTPUT_LENGTH * len(OUTPUT_CHARS)))
        self.layers = nn.Sequential(*layers)

    def forward(self, input_ids):
        one_hot = F.one_hot(input_ids, len(INPUT_CHARS)).float().flatten(1)
        logits = self.layers(one_hot)
        return logits.view(-1, OUTPUT_LENGTH, len(OUTPUT_CHARS))
