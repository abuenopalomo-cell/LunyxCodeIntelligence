from pathlib import Path

from lunyx_code_intelligence.config import load_config


def test_load_config_defaults_when_missing(tmp_path: Path) -> None:
    config = load_config(tmp_path / "missing.toml")
    assert config.provider.model == "Qwen3-1.7B"
    assert config.context.max_memory_items == 5


def test_load_config_reads_values(tmp_path: Path) -> None:
    path = tmp_path / "config.toml"
    path.write_text(
        '[provider]\nmodel = "test-model"\ntimeout_seconds = 30\n'
        '[context]\nmax_memory_items = 2\n',
        encoding="utf-8",
    )
    config = load_config(path)
    assert config.provider.model == "test-model"
    assert config.provider.timeout_seconds == 30
    assert config.context.max_memory_items == 2
