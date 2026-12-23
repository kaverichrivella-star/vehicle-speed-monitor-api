from src.neural_network import make_or_demo_network
from src.pathfinding import a_star_search, breadth_first_search


def main() -> None:
    network = make_or_demo_network()
    print("Neural network: 2 inputs -> 2 hidden neurons -> 1 output (OR pattern)")
    for pattern in ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)):
        score = network.forward(pattern)[0]
        print(f"  {pattern} -> score={score:.4f}, prediction={int(score >= 0.5)}")

    grid_size = (6, 8)
    start = (0, 0)
    goal = (5, 7)
    blocked = {
        (1, 2), (2, 2), (3, 2), (4, 2),
        (0, 5), (1, 5), (2, 5), (3, 5),
    }
    print("\nGrid pathfinding: 6x8 grid, four-direction movement")
    for name, search in (
        ("BFS", breadth_first_search),
        ("A*", a_star_search),
    ):
        route = search(grid_size, start, goal, blocked)
        print(f"  {name}: {route}")


if __name__ == "__main__":
    main()
