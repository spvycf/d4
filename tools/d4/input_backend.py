from __future__ import annotations

import time

from tools.d4.cancel import is_cancelled

_SLEEP_SLICE_MS = 20


class CancelledError(Exception):
    """操作因取消请求而中断。"""


def _get_pydirectinput():
    try:
        import pydirectinput
    except ImportError as exc:
        raise ImportError(
            "pydirectinput is required for mouse/keyboard input on Windows"
        ) from exc
    pydirectinput.FAILSAFE = False
    return pydirectinput


def sleep_ms(ms: int) -> None:
    """按小片睡眠并检查取消标志；已取消则抛出 CancelledError。"""
    if ms <= 0:
        if is_cancelled():
            raise CancelledError()
        return
    remaining_ms = ms
    while remaining_ms > 0:
        if is_cancelled():
            raise CancelledError()
        slice_ms = min(remaining_ms, _SLEEP_SLICE_MS)
        time.sleep(slice_ms / 1000.0)
        remaining_ms -= slice_ms


def get_position() -> tuple[int, int]:
    """获取当前鼠标位置。"""
    pdi = _get_pydirectinput()
    pos = pdi.position()
    return int(pos[0]), int(pos[1])


def move_to(x: int, y: int) -> None:
    """移动鼠标到指定坐标。"""
    _get_pydirectinput().moveTo(x, y)


def click_left() -> None:
    """左键单击。"""
    _get_pydirectinput().click()


def click_right() -> None:
    """右键单击。"""
    _get_pydirectinput().click(button="right")


def key_down(name: str) -> None:
    """按下指定键。"""
    _get_pydirectinput().keyDown(name)


def key_up(name: str) -> None:
    """释放指定键。"""
    _get_pydirectinput().keyUp(name)
