from __future__ import annotations

from pathlib import Path

from tools.d4.config import load_config
from tools.d4.hotkeys import register_hotkeys


def run_app(config_path: Path | None = None) -> None:
    """加载配置、注册热键并启动 GUI。"""
    path = Path(config_path) if config_path else None
    cfg = load_config(path)
    register_hotkeys(cfg)
    from tools.d4.gui.main_window import run_gui

    run_gui(cfg, path)
