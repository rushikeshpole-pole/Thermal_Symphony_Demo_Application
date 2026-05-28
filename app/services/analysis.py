from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MappedPoint:
    display_x: float
    display_y: float
    thermal_x: int
    thermal_y: int


def map_display_to_thermal(
    display_x: float,
    display_y: float,
    display_width: int,
    display_height: int,
    thermal_width: int,
    thermal_height: int,
) -> MappedPoint:
    scale_x = thermal_width / display_width
    scale_y = thermal_height / display_height
    thermal_x = min(max(int(display_x * scale_x), 0), thermal_width - 1)
    thermal_y = min(max(int(display_y * scale_y), 0), thermal_height - 1)
    return MappedPoint(display_x, display_y, thermal_x, thermal_y)


def point_temperature(temperatures: np.ndarray, mapped: MappedPoint) -> float:
    return float(temperatures[mapped.thermal_y, mapped.thermal_x])


def _point_in_polygon(x: float, y: float, polygon: list[tuple[float, float]]) -> bool:
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        intersects = ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi
        )
        if intersects:
            inside = not inside
        j = i
    return inside


def polygon_stats(
    temperatures: np.ndarray,
    polygon: list[tuple[int, int]],
) -> dict:
    if len(polygon) < 3:
        raise ValueError("Polygon requires at least 3 points")

    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]
    min_x = max(min(xs), 0)
    max_x = min(max(xs), temperatures.shape[1] - 1)
    min_y = max(min(ys), 0)
    max_y = min(max(ys), temperatures.shape[0] - 1)

    coords: list[tuple[int, int]] = []
    values: list[float] = []
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if _point_in_polygon(x + 0.5, y + 0.5, polygon):
                coords.append((x, y))
                values.append(float(temperatures[y, x]))

    if not values:
        raise ValueError("Polygon does not cover any thermal pixels")

    array = np.array(values, dtype=np.float32)
    min_index = int(np.argmin(array))
    max_index = int(np.argmax(array))
    return {
        "count": len(values),
        "min": float(array[min_index]),
        "max": float(array[max_index]),
        "mean": float(array.mean()),
        "min_point": {"x": coords[min_index][0], "y": coords[min_index][1]},
        "max_point": {"x": coords[max_index][0], "y": coords[max_index][1]},
    }

