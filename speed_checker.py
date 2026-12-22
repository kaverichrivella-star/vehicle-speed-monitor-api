import math


def check_speed(speed: float) -> str:
    if isinstance(speed, bool) or not isinstance(speed, (int, float)):
        raise TypeError("speed must be a number")
    if not math.isfinite(speed) or speed < 0:
        raise ValueError("speed must be a finite, non-negative number")

    if speed == 0:
        return "Vehicle Stopped"
    if speed <= 100:
        return "Normal Speed"
    return "Overspeed Warning"