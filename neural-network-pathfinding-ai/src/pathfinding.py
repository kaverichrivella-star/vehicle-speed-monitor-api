from collections import deque
from heapq import heappop, heappush
from itertools import count
from typing import Iterable

Position = tuple[int, int]
GridSize = tuple[int, int]

_DIRECTIONS: tuple[Position, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))


def _validate(
    grid_size: GridSize, start: Position, goal: Position, blocked: set[Position]
) -> None:
    rows, columns = grid_size
    if rows <= 0 or columns <= 0:
        raise ValueError("Grid dimensions must be positive")
    for name, position in (("start", start), ("goal", goal)):
        row, column = position
        if not (0 <= row < rows and 0 <= column < columns):
            raise ValueError(f"{name} position {position} is outside the grid")
    for position in blocked:
        row, column = position
        if not (0 <= row < rows and 0 <= column < columns):
            raise ValueError(f"Blocked position {position} is outside the grid")
    if start in blocked or goal in blocked:
        raise ValueError("Start and goal must not be blocked")


def _neighbors(
    position: Position, grid_size: GridSize, blocked: set[Position]
) -> Iterable[Position]:
    rows, columns = grid_size
    row, column = position
    for row_delta, column_delta in _DIRECTIONS:
        neighbor = (row + row_delta, column + column_delta)
        if (
            0 <= neighbor[0] < rows
            and 0 <= neighbor[1] < columns
            and neighbor not in blocked
        ):
            yield neighbor


def _reconstruct_path(
    came_from: dict[Position, Position], start: Position, goal: Position
) -> list[Position]:
    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()
    return path


def breadth_first_search(
    grid_size: GridSize,
    start: Position,
    goal: Position,
    blocked: Iterable[Position] = (),
) -> list[Position] | None:
    """Find a shortest route on a four-direction, uniform-cost grid using BFS."""
    walls = set(blocked)
    _validate(grid_size, start, goal, walls)
    frontier = deque([start])
    came_from: dict[Position, Position] = {}
    visited = {start}

    while frontier:
        current = frontier.popleft()
        if current == goal:
            return _reconstruct_path(came_from, start, goal)
        for neighbor in _neighbors(current, grid_size, walls):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                frontier.append(neighbor)
    return None


def a_star_search(
    grid_size: GridSize,
    start: Position,
    goal: Position,
    blocked: Iterable[Position] = (),
) -> list[Position] | None:
    """Find a shortest route using A* with Manhattan distance."""
    walls = set(blocked)
    _validate(grid_size, start, goal, walls)
    tie_breaker = count()

    def heuristic(position: Position) -> int:
        return abs(position[0] - goal[0]) + abs(position[1] - goal[1])

    frontier: list[tuple[int, int, Position]] = []
    heappush(frontier, (heuristic(start), next(tie_breaker), start))
    came_from: dict[Position, Position] = {}
    cost_so_far = {start: 0}

    while frontier:
        _, _, current = heappop(frontier)
        if current == goal:
            return _reconstruct_path(came_from, start, goal)
        for neighbor in _neighbors(current, grid_size, walls):
            new_cost = cost_so_far[current] + 1
            if new_cost < cost_so_far.get(neighbor, float("inf")):
                cost_so_far[neighbor] = new_cost
                came_from[neighbor] = current
                priority = new_cost + heuristic(neighbor)
                heappush(frontier, (priority, next(tie_breaker), neighbor))
    return None
