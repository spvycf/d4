from __future__ import annotations


def iter_grid_points(
    x0: int,
    y0: int,
    x_delta: int,
    y_delta: int,
    rows: int,
    cols: int,
) -> list[tuple[int, int]]:
    """按行优先顺序生成网格坐标点（行 a、列 b 与 Lua 脚本一致）。"""
    points: list[tuple[int, int]] = []
    for row in range(rows):
        for col in range(cols):
            points.append((x0 + col * x_delta, y0 + row * y_delta))
    return points
