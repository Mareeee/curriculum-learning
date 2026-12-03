from torch import nn

from .encoding import INPUT_SIZE, OUTPUT_DIGITS


class MLP(nn.Module):
    def __init__(self, hidden_size=256, hidden_layers=2):
        super().__init__()
        layers = []
        size = INPUT_SIZE
        for _ in range(hidden_layers):
            layers.append(nn.Linear(size, hidden_size))
            layers.append(nn.ReLU())
            size = hidden_size
        layers.append(nn.Linear(size, OUTPUT_DIGITS * 10))
        self.layers = nn.Sequential(*layers)

    def forward(self, x):
        return self.layers(x).view(-1, OUTPUT_DIGITS, 10)
