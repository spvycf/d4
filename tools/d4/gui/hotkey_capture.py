"""热键捕获控件：GUI 中单键热键绑定，键名与 keyboard.add_hotkey 兼容。

捕获方式：后台线程调用 ``keyboard.read_hotkey(suppress=False)``，经
``normalize_captured_key`` 规范为小写单键名（如 ``f12``、``esc``）。

限制：第一版仅支持单键，不支持 ``ctrl+`` 等组合键；macOS/Windows 上实际
捕获可能需辅助功能或管理员权限，但本模块在无权限时仍可正常 import。
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from tkinter import ttk

import keyboard

UNBOUND_LABEL = "(未绑定)"
CAPTURE_PROMPT = "请按键…"
CAPTURE_BUTTON = "捕获"
CLEAR_BUTTON = "清除"


def normalize_captured_key(raw: str) -> str:
    """将 keyboard 读到的键名规范为与 add_hotkey 兼容的小写单键名。"""
    name = keyboard.normalize_name(raw.strip())
    if "+" in name:
        raise ValueError("暂不支持组合键，请只按单个键（如 F12、Esc）")
    return name


class HotkeyCaptureRow:
    """热键配置行：标签、当前键显示、「捕获」「清除」按钮。"""

    def __init__(
        self,
        parent: ttk.Frame,
        label: str,
        key: str | None,
        on_change: Callable[[str | None], None],
    ) -> None:
        self._on_change = on_change
        self._capturing = False
        self._capture_thread: threading.Thread | None = None

        self._frame = ttk.Frame(parent)
        self._frame.columnconfigure(1, weight=1)

        ttk.Label(self._frame, text=label, width=14).grid(row=0, column=0, sticky="w")
        self._display = ttk.Label(self._frame, width=12, anchor="w")
        self._display.grid(row=0, column=1, sticky="w", padx=(4, 8))

        self._capture_btn = ttk.Button(
            self._frame, text=CAPTURE_BUTTON, command=self._start_capture, width=8
        )
        self._capture_btn.grid(row=0, column=2, padx=2)

        ttk.Button(
            self._frame, text=CLEAR_BUTTON, command=self._clear_key, width=6
        ).grid(row=0, column=3, padx=2)

        self.set_key(key)

    @property
    def frame(self) -> ttk.Frame:
        """行容器，供外部 grid/pack。"""
        return self._frame

    def set_key(self, key: str | None) -> None:
        """更新显示的热键；None 显示为「(未绑定)」。"""
        self._display.configure(text=key if key else UNBOUND_LABEL)

    def _start_capture(self) -> None:
        """进入捕获状态，后台等待单次按键。"""
        if self._capturing:
            return
        self._capturing = True
        self._capture_btn.configure(text=CAPTURE_PROMPT, state="disabled")
        self._capture_thread = threading.Thread(
            target=self._capture_worker, daemon=True, name="hotkey-capture"
        )
        self._capture_thread.start()

    def _capture_worker(self) -> None:
        """在线程中调用 read_hotkey，结果回主线程处理。"""
        try:
            raw = keyboard.read_hotkey(suppress=False)
            key = normalize_captured_key(raw)
            self._frame.after(0, lambda: self._finish_capture(key, None))
        except Exception as exc:
            self._frame.after(0, lambda: self._finish_capture(None, exc))

    def _finish_capture(self, key: str | None, error: Exception | None) -> None:
        """结束捕获，恢复按钮并通知回调。"""
        self._capturing = False
        self._capture_btn.configure(text=CAPTURE_BUTTON, state="normal")
        if error is not None:
            self._display.configure(text=str(error))
            return
        if key is not None:
            self.set_key(key)
            self._on_change(key)

    def _clear_key(self) -> None:
        """清除绑定，回调 None 并显示「(未绑定)」。"""
        self.set_key(None)
        self._on_change(None)


def attach_capture_button(
    parent: ttk.Frame,
    on_key: Callable[[str | None], None],
    *,
    label: str = "",
    key: str | None = None,
) -> HotkeyCaptureRow:
    """在 parent 下挂载一行热键捕获控件，返回 HotkeyCaptureRow 实例。"""
    row = HotkeyCaptureRow(parent, label, key, on_key)
    row.frame.pack(fill="x", pady=2)
    return row
