from pathlib import Path
import textwrap
from tools.d4.config import load_config


def test_load_config_parses_defaults(tmp_path: Path):
    p = tmp_path / "c.yaml"
    p.write_text(textwrap.dedent("""
        key_interval_ms: 50
        loop_interval_ms: 800
        buy_click_count: 33
        grid: { x_delta: 10, y_delta: 20, rows: 3, cols: 11 }
        modifiers: { ctrl: ctrl }
        buttons:
          chong_su: { x: 1, y: 2 }
          shan_bian: { x: 0, y: 0 }
          make_shen_hua: { x: 0, y: 0 }
          clear: { x: 0, y: 0 }
        hotkeys:
          print_pos: f8
          drop_items: null
          sell_items: f12
          buy_spam: ""
          shan_bian: f6
          make_shen_hua: f7
          cancel: esc
    """), encoding="utf-8")
    cfg = load_config(p)
    assert cfg.hotkeys.print_pos == "f8"
    assert cfg.hotkeys.drop_items is None
    assert cfg.hotkeys.buy_spam is None
    assert cfg.grid.x_delta == 10
    assert cfg.buttons.chong_su.x == 1
