from pathlib import Path

from tools.d4.config import load_config, save_config


def test_save_config_roundtrip(tmp_path: Path):
    src = Path(__file__).resolve().parents[1] / "config.yaml"
    cfg = load_config(src)
    out = tmp_path / "out.yaml"
    save_config(cfg, out)
    cfg2 = load_config(out)
    assert cfg2.hotkeys.sell_items == cfg.hotkeys.sell_items
    assert cfg2.grid.rows == cfg.grid.rows
    assert cfg2.buttons.clear.x == cfg.buttons.clear.x
