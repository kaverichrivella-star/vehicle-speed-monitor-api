# Neural Network Simulation & Pathfinding AI

A small, dependency-free Python project demonstrating two foundational AI ideas:

- Feed-forward propagation through input, hidden, and output layers using weighted connections, biases, and sigmoid activations.
- Grid navigation modeled as a graph, with breadth-first search (BFS) and A* search finding routes around blocked cells.

The neural-network weights are specified by hand to demonstrate inference on a simple OR pattern. This project does not train a model and is not intended as a production machine-learning framework.

## Requirements

- Python 3.10 or newer

No third-party packages are required.

## Run the demo

From this directory:

```powershell
python -m src.demo
```

The demo prints network output values and binary predictions for four two-input patterns, then prints the routes found by BFS and A* on the same grid.

## Run the tests

```powershell
python -m unittest discover -s tests -v
```

## Project structure

```text
src/
  neural_network.py  Feed-forward layers and network validation
  pathfinding.py     Grid validation, BFS, and A* search
  demo.py            Runnable examples for both topics
tests/
  test_neural_network.py
  test_pathfinding.py
```

## Neural-network model

Each layer stores one weight row and bias per neuron. A forward pass computes the weighted sum plus bias, applies the sigmoid activation, and passes the resulting values to the next layer. The example uses two input values, two hidden neurons, and one output neuron; its hand-selected weights approximate the OR function. The output is an illustrative score, not a trained or calibrated probability.

## Pathfinding model

A grid cell is represented as `(row, column)`. Cells listed in `blocked` cannot be traversed. Movement is allowed up, down, left, and right, with a cost of one per move. Both algorithms return a route including the start and goal, or `None` when no route exists. BFS and A* are optimal for this uniform-cost grid; A* uses Manhattan distance as its heuristic.
