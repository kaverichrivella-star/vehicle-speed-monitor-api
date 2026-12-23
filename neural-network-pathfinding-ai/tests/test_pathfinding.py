import unittest

from src.pathfinding import a_star_search, breadth_first_search


class PathfindingTests(unittest.TestCase):
    def assert_valid_route(self, route, start, goal, blocked) -> None:
        self.assertIsNotNone(route)
        assert route is not None
        self.assertEqual(route[0], start)
        self.assertEqual(route[-1], goal)
        self.assertTrue(all(position not in blocked for position in route))
        for current, following in zip(route, route[1:]):
            self.assertEqual(
                abs(current[0] - following[0]) + abs(current[1] - following[1]),
                1,
            )

    def test_bfs_finds_shortest_route_around_obstacles(self) -> None:
        start = (0, 0)
        goal = (4, 4)
        blocked = {(1, 1), (1, 2), (1, 3), (3, 2)}

        route = breadth_first_search((5, 5), start, goal, blocked)

        self.assert_valid_route(route, start, goal, blocked)
        self.assertEqual(len(route), 9)

    def test_a_star_finds_shortest_route_and_matches_bfs_length(self) -> None:
        start = (0, 0)
        goal = (4, 4)
        blocked = {(1, 1), (1, 2), (1, 3), (3, 2)}

        bfs_route = breadth_first_search((5, 5), start, goal, blocked)
        a_star_route = a_star_search((5, 5), start, goal, blocked)

        self.assert_valid_route(a_star_route, start, goal, blocked)
        self.assertEqual(len(a_star_route), len(bfs_route))

    def test_search_returns_none_when_goal_is_unreachable(self) -> None:
        blocked = {(0, 1), (1, 0)}

        self.assertIsNone(breadth_first_search((2, 2), (0, 0), (1, 1), blocked))
        self.assertIsNone(a_star_search((2, 2), (0, 0), (1, 1), blocked))

    def test_start_equal_to_goal_returns_single_cell(self) -> None:
        self.assertEqual(breadth_first_search((2, 2), (1, 1), (1, 1)), [(1, 1)])
        self.assertEqual(a_star_search((2, 2), (1, 1), (1, 1)), [(1, 1)])

    def test_rejects_out_of_bounds_start(self) -> None:
        with self.assertRaisesRegex(ValueError, "start position"):
            a_star_search((3, 3), (-1, 0), (2, 2))

    def test_rejects_blocked_goal(self) -> None:
        with self.assertRaisesRegex(ValueError, "must not be blocked"):
            breadth_first_search((3, 3), (0, 0), (2, 2), {(2, 2)})


if __name__ == "__main__":
    unittest.main()
