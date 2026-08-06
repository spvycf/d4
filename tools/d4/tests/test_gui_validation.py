import pytest

from tools.d4.config import AppConfig, ButtonsConfig, GridConfig, HotkeysConfig, Point
from tools.d4.gui.validation import find_hotkey_conflicts, validate_positive_ints


def test_find_hotkey_conflicts_detects_duplicate():
    hk = HotkeysConfig(
        print_pos="f8",
        drop_items="f8",
        sell_items="f12",
        buy_spam=None,
        shan_bian=None,
        make_shen_hua=None,
        cancel="esc",
    )
    conflicts = find_hotkey_conflicts(hk)
    assert any(c[0] == "f8" for c in conflicts)


def test_find_hotkey_conflicts_ignores_none():
    hk = HotkeysConfig(
        print_pos=None,
        drop_items=None,
        sell_items="f12",
        buy_spam=None,
        shan_bian=None,
        make_shen_hua=None,
        cancel="esc",
    )
    assert find_hotkey_conflicts(hk) == []


def _make_cfg(**overrides) -> AppConfig:
    defaults = dict(
        key_interval_ms=50,
        loop_interval_ms=800,
        buy_click_count=33,
        grid=GridConfig(x_delta=80, y_delta=80, rows=3, cols=11),
        modifiers_ctrl="ctrl",
        buttons=ButtonsConfig(
            chong_su=Point(0, 0),
            shan_bian=Point(0, 0),
            make_shen_hua=Point(0, 0),
            clear=Point(0, 0),
        ),
        hotkeys=HotkeysConfig(
            print_pos="f8",
            drop_items="f9",
            sell_items="f12",
            buy_spam="f10",
            shan_bian="f6",
            make_shen_hua="f7",
            cancel="esc",
        ),
    )
    defaults.update(overrides)
    return AppConfig(**defaults)


def test_validate_positive_ints_accepts_valid_config():
    validate_positive_ints(_make_cfg())


def test_validate_positive_ints_rejects_zero_rows():
    cfg = _make_cfg(grid=GridConfig(x_delta=80, y_delta=80, rows=0, cols=11))
    with pytest.raises(ValueError, match="rows"):
        validate_positive_ints(cfg)
