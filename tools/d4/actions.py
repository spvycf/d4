from __future__ import annotations

from tools.d4.config import AppConfig, Point
from tools.d4.grid import iter_grid_points
from tools.d4.input_backend import (
    CancelledError,
    click_left,
    click_right,
    get_position,
    key_down,
    key_up,
    move_to,
    sleep_ms,
)

__all__ = [
    "CancelledError",
    "buy_spam",
    "drop_items",
    "make_shen_hua",
    "print_mouse_pos",
    "require_button",
    "sell_items",
    "shan_bian",
]


def require_button(p: Point, name: str) -> None:
    """校验按钮坐标已校准；未校准则抛出 ValueError。"""
    if p.x == 0 and p.y == 0:
        raise ValueError(f"{name} 未校准")


def print_mouse_pos() -> None:
    """打印当前鼠标位置坐标。"""
    x, y = get_position()
    print(f"当前鼠标位置坐标: {x}, {y}")


def drop_items(cfg: AppConfig) -> None:
    """仍装备：按住 Ctrl 遍历背包网格并左键点击。"""
    x0, y0 = get_position()
    key_down(cfg.modifiers_ctrl)
    try:
        for x, y in _iter_cfg_grid(cfg, x0, y0):
            move_to(x, y)
            sleep_ms(cfg.key_interval_ms)
            click_left()
            sleep_ms(cfg.key_interval_ms)
    finally:
        key_up(cfg.modifiers_ctrl)


def sell_items(cfg: AppConfig) -> None:
    """卖装备：遍历背包网格并右键点击。"""
    x0, y0 = get_position()
    for x, y in _iter_cfg_grid(cfg, x0, y0):
        move_to(x, y)
        sleep_ms(cfg.key_interval_ms)
        click_right()
        sleep_ms(cfg.key_interval_ms)


def buy_spam(cfg: AppConfig) -> None:
    """连按右键购买（赌装备）。"""
    for _ in range(cfg.buy_click_count):
        sleep_ms(cfg.key_interval_ms)
        click_right()
        sleep_ms(cfg.key_interval_ms)


def shan_bian(cfg: AppConfig) -> None:
    """批量嬗变：每格右键后依次点击嬗变、重塑、清除按钮。"""
    require_button(cfg.buttons.shan_bian, "shan_bian")
    require_button(cfg.buttons.chong_su, "chong_su")
    require_button(cfg.buttons.clear, "clear")
    x0, y0 = get_position()
    _run_grid_button_sequence(cfg, x0, y0, cfg.buttons.shan_bian)


def make_shen_hua(cfg: AppConfig) -> None:
    """批量制作神话：每格右键后依次点击制作神话、重塑、清除按钮。"""
    require_button(cfg.buttons.make_shen_hua, "make_shen_hua")
    require_button(cfg.buttons.chong_su, "chong_su")
    require_button(cfg.buttons.clear, "clear")
    x0, y0 = get_position()
    _run_grid_button_sequence(cfg, x0, y0, cfg.buttons.make_shen_hua)


def _iter_cfg_grid(cfg: AppConfig, x0: int, y0: int) -> list[tuple[int, int]]:
    return iter_grid_points(
        x0,
        y0,
        cfg.grid.x_delta,
        cfg.grid.y_delta,
        cfg.grid.rows,
        cfg.grid.cols,
    )


def _run_grid_button_sequence(
    cfg: AppConfig,
    x0: int,
    y0: int,
    action_button: Point,
) -> None:
    """遍历网格：右键格子 → 功能按钮 → 重塑 → 清除。"""
    for x, y in _iter_cfg_grid(cfg, x0, y0):
        move_to(x, y)
        sleep_ms(cfg.key_interval_ms)
        click_right()
        sleep_ms(cfg.key_interval_ms)
        _click_button(action_button, cfg)
        _click_button(cfg.buttons.chong_su, cfg)
        _click_button(cfg.buttons.clear, cfg)
        sleep_ms(cfg.loop_interval_ms)


def _click_button(button: Point, cfg: AppConfig) -> None:
    move_to(button.x, button.y)
    sleep_ms(cfg.key_interval_ms)
    click_left()
    sleep_ms(cfg.key_interval_ms)
