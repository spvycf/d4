from __future__ import annotations

from pathlib import Path

import keyboard

from tools.d4.config import load_config
from tools.d4.hotkeys import register_hotkeys


def run_app(config_path: Path | None = None) -> None:
    """加载配置、注册热键并阻塞等待按键。"""
    cfg = load_config(config_path)
    register_hotkeys(cfg)
    print("D4 热键助手已启动，按 Ctrl+C 退出控制台。")
    keyboard.wait()
