from __future__ import annotations

import threading
from collections.abc import Callable

import keyboard

from tools.d4 import actions
from tools.d4.cancel import clear_cancel, request_cancel
from tools.d4.config import AppConfig
from tools.d4.input_backend import CancelledError

_busy_lock = threading.Lock()
_busy = False
_current_cfg: AppConfig | None = None


def is_busy() -> bool:
    """查询是否有热键动作正在执行。"""
    with _busy_lock:
        return _busy


def unregister_hotkeys() -> None:
    """注销全部已注册热键。"""
    if hasattr(keyboard, "unhook_all_hotkeys"):
        keyboard.unhook_all_hotkeys()
    else:
        keyboard.unhook_all()


def rebind(cfg: AppConfig) -> None:
    """重新绑定热键与当前配置。"""
    unregister_hotkeys()
    register_hotkeys(cfg)


def _try_acquire_busy() -> bool:
    """尝试占用 busy 标志；已占用则返回 False。"""
    global _busy
    with _busy_lock:
        if _busy:
            return False
        _busy = True
        return True


def _release_busy() -> None:
    """释放 busy 标志。"""
    global _busy
    with _busy_lock:
        _busy = False


def _start_action(name: str, fn: Callable[[], None]) -> None:
    """在守护线程中执行动作，互斥保护。"""
    if not _try_acquire_busy():
        print(f"忽略热键 {name}：已有操作进行中")
        return

    clear_cancel()

    def worker() -> None:
        try:
            fn()
        except CancelledError:
            print(f"热键 {name}：操作已取消")
        except Exception as exc:
            print(f"热键 {name}：操作失败 — {exc}")
        finally:
            _release_busy()

    threading.Thread(target=worker, daemon=True).start()


def _action_with_current(action: Callable[[AppConfig], None]) -> Callable[[], None]:
    def run() -> None:
        assert _current_cfg is not None
        action(_current_cfg)

    return run


def register_hotkeys(cfg: AppConfig) -> None:
    """按配置注册热键；仅非 None 的键才会绑定。"""
    global _current_cfg
    _current_cfg = cfg

    hk = cfg.hotkeys
    bindings: list[tuple[str | None, str, Callable[[], None]]] = [
        (hk.print_pos, "print_pos", actions.print_mouse_pos),
        (hk.drop_items, "drop_items", _action_with_current(actions.drop_items)),
        (hk.sell_items, "sell_items", _action_with_current(actions.sell_items)),
        (hk.buy_spam, "buy_spam", _action_with_current(actions.buy_spam)),
        (hk.shan_bian, "shan_bian", _action_with_current(actions.shan_bian)),
        (hk.make_shen_hua, "make_shen_hua", _action_with_current(actions.make_shen_hua)),
    ]

    for key, name, fn in bindings:
        if key is not None:
            keyboard.add_hotkey(key, lambda n=name, f=fn: _start_action(n, f))

    if hk.cancel is not None:
        keyboard.add_hotkey(hk.cancel, request_cancel)
