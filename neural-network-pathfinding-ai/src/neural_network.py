from dataclasses import dataclass
from math import exp, isfinite
from typing import Sequence


def _sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + exp(-value))
    exp_value = exp(value)
    return exp_value / (1.0 + exp_value)


@dataclass(frozen=True)
class Layer:
    weights: tuple[tuple[float, ...], ...]
    biases: tuple[float, ...]

    def __post_init__(self) -> None:
        if not self.weights or len(self.weights) != len(self.biases):
            raise ValueError("A layer needs one bias for each non-empty weight row")
        input_count = len(self.weights[0])
        if input_count == 0 or any(len(row) != input_count for row in self.weights):
            raise ValueError("All neurons in a layer must have the same non-zero input count")
        if not all(isfinite(value) for row in self.weights for value in row):
            raise ValueError("Weights must be finite numbers")
        if not all(isfinite(value) for value in self.biases):
            raise ValueError("Biases must be finite numbers")

    @property
    def input_count(self) -> int:
        return len(self.weights[0])

    @property
    def neuron_count(self) -> int:
        return len(self.weights)

    def forward(self, inputs: Sequence[float]) -> tuple[float, ...]:
        if len(inputs) != self.input_count:
            raise ValueError(
                f"Expected {self.input_count} inputs for this layer, got {len(inputs)}"
            )
        return tuple(
            _sigmoid(sum(weight * value for weight, value in zip(row, inputs)) + bias)
            for row, bias in zip(self.weights, self.biases)
        )


@dataclass(frozen=True)
class NeuralNetwork:
    layers: tuple[Layer, ...]

    def __post_init__(self) -> None:
        if not self.layers:
            raise ValueError("A neural network must contain at least one layer")
        for previous, current in zip(self.layers, self.layers[1:]):
            if current.input_count != previous.neuron_count:
                raise ValueError(
                    "Layer dimensions do not match: each layer must accept "
                    "the previous layer's neuron count"
                )

    def forward(self, inputs: Sequence[float]) -> tuple[float, ...]:
        values = tuple(inputs)
        if not values or not all(isfinite(value) for value in values):
            raise ValueError("Inputs must be a non-empty sequence of finite numbers")
        for layer in self.layers:
            values = layer.forward(values)
        return values


def make_or_demo_network() -> NeuralNetwork:
    """Create a fixed 2-2-1 network whose output approximates logical OR."""
    return NeuralNetwork(
        layers=(
            Layer(
                weights=((8.0, 0.0), (0.0, 8.0)),
                biases=(-4.0, -4.0),
            ),
            Layer(
                weights=((8.0, 8.0),),
                biases=(-4.0,),
            ),
        )
    )
