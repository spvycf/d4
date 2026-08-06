from __future__ import annotations

import threading

_cancel_event = threading.Event()


def request_cancel() -> None:
    """请求取消当前操作。"""
    _cancel_event.set()


def clear_cancel() -> None:
    """清除取消标志。"""
    _cancel_event.clear()


def is_cancelled() -> bool:
    """是否已请求取消。"""
    return _cancel_event.is_set()
