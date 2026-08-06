from __future__ import annotations

from dataclasses import fields

from tools.d4.config import AppConfig, HotkeysConfig


def find_hotkey_conflicts(hotkeys: HotkeysConfig) -> list[tuple[str, str, str]]:
    """检测热键冲突，返回 (键, 动作A, 动作B) 列表；忽略 None 热键。"""
    by_key: dict[str, list[str]] = {}
    for field in fields(hotkeys):
        key = getattr(hotkeys, field.name)
        if key is None:
            continue
        by_key.setdefault(key, []).append(field.name)

    conflicts: list[tuple[str, str, str]] = []
    for key, actions in by_key.items():
        if len(actions) < 2:
            continue
        for i in range(len(actions)):
            for j in range(i + 1, len(actions)):
                conflicts.append((key, actions[i], actions[j]))
    return conflicts


def validate_positive_ints(cfg: AppConfig) -> None:
    """校验配置中的正整数约束；不满足时抛出 ValueError。"""
    _require_int("key_interval_ms", cfg.key_interval_ms)
    _require_int("loop_interval_ms", cfg.loop_interval_ms)
    _require_int("buy_click_count", cfg.buy_click_count)
    _require_int("x_delta", cfg.grid.x_delta)
    _require_int("y_delta", cfg.grid.y_delta)
    _require_int("rows", cfg.grid.rows)
    _require_int("cols", cfg.grid.cols)
    _require_int_ge("key_interval_ms", cfg.key_interval_ms, 1)
    _require_int_ge("loop_interval_ms", cfg.loop_interval_ms, 1)
    _require_int_ge("buy_click_count", cfg.buy_click_count, 1)
    _require_int_ge("rows", cfg.grid.rows, 1)
    _require_int_ge("cols", cfg.grid.cols, 1)


def _require_int(name: str, value: object) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} 必须为 int")


def _require_int_ge(name: str, value: object, minimum: int) -> None:
    _require_int(name, value)
    if value < minimum:
        raise ValueError(f"{name} 必须 >= {minimum}")
