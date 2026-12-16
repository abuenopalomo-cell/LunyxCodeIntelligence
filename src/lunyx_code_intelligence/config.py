"""Configuration loading for Lunyx Code Intelligence."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProviderConfig:
    base_url: str = "http://127.0.0.1:8080/v1"
    model: str = "Qwen3-1.7B"
    timeout_seconds: int = 120


@dataclass(frozen=True)
class MemoryConfig:
    database_path: str = "~/.local/share/lunyx-code-intelligence/memory.sqlite3"


@dataclass(frozen=True)
class ContextConfig:
    max_memory_items: int = 5


@dataclass(frozen=True)
class AppConfig:
    provider: ProviderConfig = ProviderConfig()
    memory: MemoryConfig = MemoryConfig()
    context: ContextConfig = ContextConfig()


def default_config_path() -> Path:
    override = os.environ.get("LUNYX_CONFIG")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config/lunyx-code-intelligence/config.toml"


def load_config(path: Path | None = None) -> AppConfig:
    config_path = path or default_config_path()
    if not config_path.exists():
        return AppConfig()

    with config_path.open("rb") as handle:
        raw = tomllib.load(handle)

    provider = raw.get("provider", {})
    memory = raw.get("memory", {})
    context = raw.get("context", {})

    timeout = int(provider.get("timeout_seconds", 120))
    max_items = int(context.get("max_memory_items", 5))
    if timeout < 1:
        raise ValueError("provider.timeout_seconds must be greater than zero")
    if max_items < 0:
        raise ValueError("context.max_memory_items cannot be negative")

    return AppConfig(
        provider=ProviderConfig(
            base_url=str(provider.get("base_url", ProviderConfig.base_url)).rstrip("/"),
            model=str(provider.get("model", ProviderConfig.model)),
            timeout_seconds=timeout,
        ),
        memory=MemoryConfig(
            database_path=str(memory.get("database_path", MemoryConfig.database_path))
        ),
        context=ContextConfig(max_memory_items=max_items),
    )
