from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

_DEFAULT_CONFIG_PATH = Path(__file__).with_name("config.yaml")


@dataclass
class Point:
    """坐标点"""

    x: int
    y: int


@dataclass
class GridConfig:
    """网格配置"""

    x_delta: int
    y_delta: int
    rows: int
    cols: int


@dataclass
class ButtonsConfig:
    """按钮坐标配置"""

    chong_su: Point
    shan_bian: Point
    make_shen_hua: Point
    clear: Point


@dataclass
class HotkeysConfig:
    """热键配置"""

    print_pos: str | None
    drop_items: str | None
    sell_items: str | None
    buy_spam: str | None
    shan_bian: str | None
    make_shen_hua: str | None
    cancel: str | None


@dataclass
class AppConfig:
    """应用配置"""

    key_interval_ms: int
    loop_interval_ms: int
    buy_click_count: int
    grid: GridConfig
    modifiers_ctrl: str
    buttons: ButtonsConfig
    hotkeys: HotkeysConfig


def _parse_point(data: dict[str, Any]) -> Point:
    return Point(x=int(data["x"]), y=int(data["y"]))


def _parse_hotkey(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    return str(value)


def load_config(path: str | Path | None = None) -> AppConfig:
    config_path = Path(path) if path is not None else _DEFAULT_CONFIG_PATH
    with config_path.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    hotkeys_raw = raw.get("hotkeys") or {}
    modifiers_raw = raw.get("modifiers") or {}
    grid_raw = raw["grid"]
    buttons_raw = raw["buttons"]

    return AppConfig(
        key_interval_ms=int(raw["key_interval_ms"]),
        loop_interval_ms=int(raw["loop_interval_ms"]),
        buy_click_count=int(raw["buy_click_count"]),
        grid=GridConfig(
            x_delta=int(grid_raw["x_delta"]),
            y_delta=int(grid_raw["y_delta"]),
            rows=int(grid_raw["rows"]),
            cols=int(grid_raw["cols"]),
        ),
        modifiers_ctrl=str(modifiers_raw["ctrl"]),
        buttons=ButtonsConfig(
            chong_su=_parse_point(buttons_raw["chong_su"]),
            shan_bian=_parse_point(buttons_raw["shan_bian"]),
            make_shen_hua=_parse_point(buttons_raw["make_shen_hua"]),
            clear=_parse_point(buttons_raw["clear"]),
        ),
        hotkeys=HotkeysConfig(
            print_pos=_parse_hotkey(hotkeys_raw.get("print_pos")),
            drop_items=_parse_hotkey(hotkeys_raw.get("drop_items")),
            sell_items=_parse_hotkey(hotkeys_raw.get("sell_items")),
            buy_spam=_parse_hotkey(hotkeys_raw.get("buy_spam")),
            shan_bian=_parse_hotkey(hotkeys_raw.get("shan_bian")),
            make_shen_hua=_parse_hotkey(hotkeys_raw.get("make_shen_hua")),
            cancel=_parse_hotkey(hotkeys_raw.get("cancel")),
        ),
    )
