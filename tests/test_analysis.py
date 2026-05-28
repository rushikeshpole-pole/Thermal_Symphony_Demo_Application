import numpy as np

from app.services.analysis import map_display_to_thermal, polygon_stats


def test_map_display_to_thermal_scales_coordinates() -> None:
    mapped = map_display_to_thermal(640, 512, 1280, 1024, 640, 512)
    assert mapped.thermal_x == 320
    assert mapped.thermal_y == 256


def test_polygon_stats_returns_expected_summary() -> None:
    temperatures = np.arange(25, dtype=np.float32).reshape((5, 5))
    polygon = [(1, 1), (3, 1), (3, 3), (1, 3)]
    stats = polygon_stats(temperatures, polygon)
    assert stats["count"] > 0
    assert stats["min"] == 6.0
    assert stats["max"] == 12.0
