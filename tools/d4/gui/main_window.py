"""D4 热键助手主窗口：配置表单、热键捕获、保存热更新。"""

from __future__ import annotations

from pathlib import Path
from tkinter import messagebox, ttk
import tkinter as tk

from tools.d4.config import (
    AppConfig,
    ButtonsConfig,
    GridConfig,
    HotkeysConfig,
    Point,
    load_config,
    save_config,
)
from tools.d4.gui.hotkey_capture import HotkeyCaptureRow, attach_capture_button
from tools.d4.gui.validation import find_hotkey_conflicts, validate_positive_ints
from tools.d4.hotkeys import is_busy, rebind, unregister_hotkeys
from tools.d4.input_backend import get_position

_HOTKEY_FIELDS: tuple[tuple[str, str], ...] = (
    ("print_pos", "打印坐标"),
    ("drop_items", "仍装备"),
    ("sell_items", "卖装备"),
    ("buy_spam", "连点购买"),
    ("shan_bian", "嬗变"),
    ("make_shen_hua", "制作神话"),
    ("cancel", "急停"),
)

_BUTTON_FIELDS: tuple[tuple[str, str], ...] = (
    ("chong_su", "重铸"),
    ("shan_bian", "嬗变按钮"),
    ("make_shen_hua", "制作神话按钮"),
    ("clear", "清除"),
)

_INT_FIELDS: tuple[tuple[str, str], ...] = (
    ("key_interval_ms", "按键间隔 (ms)"),
    ("loop_interval_ms", "循环间隔 (ms)"),
    ("buy_click_count", "连点次数"),
    ("x_delta", "格子 X 间距"),
    ("y_delta", "格子 Y 间距"),
    ("rows", "背包行数"),
    ("cols", "背包列数"),
)

_CANCEL_CLEAR_WARNING = "清除急停热键后将无法按键取消进行中的操作，确定继续？"


class MainWindow:
    """主配置窗口：编辑热键、节奏、网格与按钮坐标。"""

    def __init__(
        self, root: tk.Tk, cfg: AppConfig, config_path: Path | None
    ) -> None:
        self._root = root
        self._cfg = cfg
        self._path = config_path
        self._hotkeys: dict[str, str | None] = {}
        self._hotkey_rows: dict[str, HotkeyCaptureRow] = {}
        self._int_entries: dict[str, ttk.Entry] = {}
        self._button_xy: dict[str, tuple[ttk.Entry, ttk.Entry]] = {}
        self._ctrl_entry: ttk.Entry | None = None
        self._status: ttk.Label | None = None

        self._setup_window()
        content = self._build_scrollable_content()
        self._build_hotkey_section(content)
        self._build_timing_grid_section(content)
        self._build_buttons_section(content)
        self._build_modifiers_section(content)
        self._build_action_bar(content)
        self._populate_form(cfg)
        self._root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _setup_window(self) -> None:
        self._root.title("D4 热键助手")
        self._root.geometry("520x640")
        self._root.minsize(480, 400)

    def _build_scrollable_content(self) -> ttk.Frame:
        outer = ttk.Frame(self._root, padding=8)
        outer.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=canvas.yview)
        content = ttk.Frame(canvas)

        content.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        def _on_canvas_configure(event: tk.Event) -> None:
            canvas.itemconfigure(canvas_window, width=event.width)

        canvas.bind("<Configure>", _on_canvas_configure)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        return content

    def _section_label(self, parent: ttk.Frame, text: str) -> None:
        ttk.Label(parent, text=text, font=("", 10, "bold")).pack(
            anchor=tk.W, pady=(12, 4)
        )

    def _build_hotkey_section(self, parent: ttk.Frame) -> None:
        self._section_label(parent, "热键")
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X)
        for field, label in _HOTKEY_FIELDS:
            key = getattr(self._cfg.hotkeys, field)
            self._hotkeys[field] = key
            if field == "cancel":
                on_change = self._make_cancel_change_handler()
            else:
                on_change = self._make_hotkey_change_handler(field)
            row = attach_capture_button(frame, on_change, label=label, key=key)
            self._hotkey_rows[field] = row

    def _make_hotkey_change_handler(self, field: str):
        def on_change(key: str | None) -> None:
            self._hotkeys[field] = key

        return on_change

    def _make_cancel_change_handler(self):
        def on_change(key: str | None) -> None:
            if key is None and self._hotkeys.get("cancel") is not None:
                if not messagebox.askokcancel("警告", _CANCEL_CLEAR_WARNING):
                    prev = self._hotkeys["cancel"]
                    self._hotkey_rows["cancel"].set_key(prev)
                    return
            self._hotkeys["cancel"] = key

        return on_change

    def _build_timing_grid_section(self, parent: ttk.Frame) -> None:
        self._section_label(parent, "节奏与网格")
        grid_frame = ttk.Frame(parent)
        grid_frame.pack(fill=tk.X)
        for idx, (field, label) in enumerate(_INT_FIELDS):
            row, col = divmod(idx, 2)
            cell = ttk.Frame(grid_frame)
            cell.grid(row=row, column=col, sticky=tk.W, padx=(0, 16), pady=2)
            ttk.Label(cell, text=label, width=16).pack(side=tk.LEFT)
            entry = ttk.Entry(cell, width=8)
            entry.pack(side=tk.LEFT)
            self._int_entries[field] = entry

    def _build_buttons_section(self, parent: ttk.Frame) -> None:
        self._section_label(parent, "按钮坐标")
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X)
        for field, label in _BUTTON_FIELDS:
            row = ttk.Frame(frame)
            row.pack(fill=tk.X, pady=2)
            ttk.Label(row, text=label, width=14).pack(side=tk.LEFT)
            x_entry = ttk.Entry(row, width=6)
            x_entry.pack(side=tk.LEFT, padx=2)
            ttk.Label(row, text="Y").pack(side=tk.LEFT)
            y_entry = ttk.Entry(row, width=6)
            y_entry.pack(side=tk.LEFT, padx=2)
            ttk.Button(
                row,
                text="读取鼠标",
                command=lambda f=field: self._read_mouse_for_button(f),
                width=10,
            ).pack(side=tk.LEFT, padx=8)
            self._button_xy[field] = (x_entry, y_entry)

    def _build_modifiers_section(self, parent: ttk.Frame) -> None:
        self._section_label(parent, "修饰键")
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=2)
        ttk.Label(row, text="Ctrl 键名", width=14).pack(side=tk.LEFT)
        self._ctrl_entry = ttk.Entry(row, width=12)
        self._ctrl_entry.pack(side=tk.LEFT)

    def _build_action_bar(self, parent: ttk.Frame) -> None:
        bar = ttk.Frame(parent)
        bar.pack(fill=tk.X, pady=(16, 8))
        ttk.Button(bar, text="保存并热更新", command=self.on_save).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(bar, text="从文件重载", command=self.on_reload).pack(side=tk.LEFT)
        self._status = ttk.Label(parent, text="", anchor=tk.W)
        self._status.pack(fill=tk.X, pady=(4, 0))

    def _populate_form(self, cfg: AppConfig) -> None:
        self._set_int_entry("key_interval_ms", cfg.key_interval_ms)
        self._set_int_entry("loop_interval_ms", cfg.loop_interval_ms)
        self._set_int_entry("buy_click_count", cfg.buy_click_count)
        self._set_int_entry("x_delta", cfg.grid.x_delta)
        self._set_int_entry("y_delta", cfg.grid.y_delta)
        self._set_int_entry("rows", cfg.grid.rows)
        self._set_int_entry("cols", cfg.grid.cols)
        if self._ctrl_entry is not None:
            self._ctrl_entry.delete(0, tk.END)
            self._ctrl_entry.insert(0, cfg.modifiers_ctrl)
        for field, _ in _BUTTON_FIELDS:
            point = getattr(cfg.buttons, field)
            x_entry, y_entry = self._button_xy[field]
            x_entry.delete(0, tk.END)
            x_entry.insert(0, str(point.x))
            y_entry.delete(0, tk.END)
            y_entry.insert(0, str(point.y))
        for field, _ in _HOTKEY_FIELDS:
            key = getattr(cfg.hotkeys, field)
            self._hotkeys[field] = key
            self._hotkey_rows[field].set_key(key)

    def _set_int_entry(self, field: str, value: int) -> None:
        entry = self._int_entries[field]
        entry.delete(0, tk.END)
        entry.insert(0, str(value))

    def _read_mouse_for_button(self, field: str) -> None:
        try:
            x, y = get_position()
        except Exception as exc:
            messagebox.showerror("读取失败", str(exc))
            return
        x_entry, y_entry = self._button_xy[field]
        x_entry.delete(0, tk.END)
        x_entry.insert(0, str(x))
        y_entry.delete(0, tk.END)
        y_entry.insert(0, str(y))
        self._set_status(f"已读取 {field} 坐标: ({x}, {y})")

    def _parse_int_entry(self, label: str, entry: ttk.Entry) -> int:
        text = entry.get().strip()
        if not text:
            raise ValueError(f"{label} 不能为空")
        try:
            value = int(text)
        except ValueError as exc:
            raise ValueError(f"{label} 必须为整数") from exc
        if isinstance(value, bool):
            raise ValueError(f"{label} 必须为整数")
        return value

    def _parse_button_point(self, label: str, x_entry: ttk.Entry, y_entry: ttk.Entry) -> Point:
        return Point(
            x=self._parse_int_entry(f"{label} X", x_entry),
            y=self._parse_int_entry(f"{label} Y", y_entry),
        )

    def _build_hotkeys_config(self) -> HotkeysConfig:
        return HotkeysConfig(
            print_pos=self._hotkeys.get("print_pos"),
            drop_items=self._hotkeys.get("drop_items"),
            sell_items=self._hotkeys.get("sell_items"),
            buy_spam=self._hotkeys.get("buy_spam"),
            shan_bian=self._hotkeys.get("shan_bian"),
            make_shen_hua=self._hotkeys.get("make_shen_hua"),
            cancel=self._hotkeys.get("cancel"),
        )

    def _build_config_from_form(self) -> AppConfig:
        hotkeys = self._build_hotkeys_config()
        conflicts = find_hotkey_conflicts(hotkeys)
        if conflicts:
            key, a, b = conflicts[0]
            raise ValueError(f"热键冲突: {key} 同时绑定 {a} 与 {b}")

        buttons = ButtonsConfig(
            chong_su=self._parse_button_point("重铸", *self._button_xy["chong_su"]),
            shan_bian=self._parse_button_point("嬗变按钮", *self._button_xy["shan_bian"]),
            make_shen_hua=self._parse_button_point(
                "制作神话按钮", *self._button_xy["make_shen_hua"]
            ),
            clear=self._parse_button_point("清除", *self._button_xy["clear"]),
        )
        ctrl_text = ""
        if self._ctrl_entry is not None:
            ctrl_text = self._ctrl_entry.get().strip()
        if not ctrl_text:
            raise ValueError("Ctrl 键名不能为空")

        cfg = AppConfig(
            key_interval_ms=self._parse_int_entry(
                "按键间隔", self._int_entries["key_interval_ms"]
            ),
            loop_interval_ms=self._parse_int_entry(
                "循环间隔", self._int_entries["loop_interval_ms"]
            ),
            buy_click_count=self._parse_int_entry(
                "连点次数", self._int_entries["buy_click_count"]
            ),
            grid=GridConfig(
                x_delta=self._parse_int_entry("格子 X 间距", self._int_entries["x_delta"]),
                y_delta=self._parse_int_entry("格子 Y 间距", self._int_entries["y_delta"]),
                rows=self._parse_int_entry("背包行数", self._int_entries["rows"]),
                cols=self._parse_int_entry("背包列数", self._int_entries["cols"]),
            ),
            modifiers_ctrl=ctrl_text,
            buttons=buttons,
            hotkeys=hotkeys,
        )
        validate_positive_ints(cfg)
        return cfg

    def on_save(self) -> None:
        if is_busy():
            messagebox.showwarning("无法保存", "请先结束当前动作或按急停")
            return
        try:
            cfg = self._build_config_from_form()
        except ValueError as exc:
            messagebox.showerror("校验失败", str(exc))
            return
        old = self._cfg
        try:
            save_config(cfg, self._path)
            rebind(cfg)
            self._cfg = cfg
            self._set_status("已保存并热更新")
        except Exception as exc:
            try:
                rebind(old)
            except Exception:
                pass
            messagebox.showerror("保存/热更新失败", str(exc))

    def on_reload(self) -> None:
        if is_busy():
            messagebox.showwarning("无法重载", "请先结束当前动作或按急停")
            return
        try:
            cfg = load_config(self._path)
            rebind(cfg)
            self._cfg = cfg
            self._populate_form(cfg)
            self._set_status("已从文件重载")
        except Exception as exc:
            messagebox.showerror("重载失败", str(exc))

    def on_close(self) -> None:
        unregister_hotkeys()
        self._root.destroy()

    def _set_status(self, message: str) -> None:
        if self._status is not None:
            self._status.configure(text=message)


def run_gui(cfg: AppConfig, config_path: Path | None = None) -> None:
    """启动主窗口并阻塞于 mainloop；关闭时注销热键。"""
    root = tk.Tk()
    MainWindow(root, cfg, config_path)
    root.mainloop()
