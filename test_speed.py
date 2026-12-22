import math

import pytest

from speed_checker import check_speed


@pytest.mark.parametrize(
    ("speed", "expected"),
    [
        (0, "Vehicle Stopped"),
        (1, "Normal Speed"),
        (30, "Normal Speed"),
        (40, "Normal Speed"),
        (100, "Normal Speed"),
        (101, "Overspeed Warning"),
    ],
)
def test_valid_speeds(speed, expected):
    assert check_speed(speed) == expected


@pytest.mark.parametrize(
    ("speed", "expected"),
    [
        (0, "Vehicle Stopped"),
        (1, "Normal Speed"),
        (30, "Normal Speed"),
        (100, "Normal Speed"),
        (101, "Overspeed Warning"),
    ],
)
def test_rule_boundaries(speed, expected):
    assert check_speed(speed) == expected


@pytest.mark.parametrize("speed", [-1, math.nan, math.inf, -math.inf])
def test_rejects_negative_or_non_finite_speeds(speed):
    with pytest.raises(ValueError):
        check_speed(speed)


@pytest.mark.parametrize("speed", [None, "30", True])
def test_rejects_non_numeric_speeds(speed):
    with pytest.raises(TypeError):
        check_speed(speed)