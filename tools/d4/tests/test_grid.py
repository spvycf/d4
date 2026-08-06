from tools.d4.grid import iter_grid_points


def test_iter_grid_points_order():
    pts = iter_grid_points(100, 200, 10, 20, rows=2, cols=3)
    assert pts == [
        (100, 200), (110, 200), (120, 200),
        (100, 220), (110, 220), (120, 220),
    ]
