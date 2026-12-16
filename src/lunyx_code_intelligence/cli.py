"""Command-line interface."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from . import __version__
from .config import default_config_path, load_config
from .orchestrator import CodingOrchestrator
from .providers.openai_compatible import ProviderError
from .validation import run_quality_checks

CONFIG_TEMPLATE = """[provider]
base_url = "http://127.0.0.1:8080/v1"
model = "Qwen3-1.7B"
timeout_seconds = 120

[memory]
database_path = "~/.local/share/lunyx-code-intelligence/memory.sqlite3"

[context]
max_memory_items = 5
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lunyx-code", description="Lunyx Code Intelligence")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="create the default configuration")
    sub.add_parser("doctor", help="show configuration and endpoint details")

    ask = sub.add_parser("ask", help="send a coding task to the configured model")
    ask.add_argument("prompt", nargs="+", help="task or question")

    history = sub.add_parser("history", help="show recent stored conversation messages")
    history.add_argument("--limit", type=int, default=10)

    check = sub.add_parser("check", help="run fixed, allowlisted quality tools")
    check.add_argument("--project", default=".", help="project directory")
    check.add_argument(
        "--tools",
        nargs="+",
        choices=("ruff", "mypy", "pytest"),
        default=["ruff", "pytest"],
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "init":
        path = default_config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            print(f"Config already exists: {path}")
            return
        path.write_text(CONFIG_TEMPLATE, encoding="utf-8")
        print(f"Created config: {path}")
        return

    config = load_config()
    if args.command == "doctor":
        print(f"Lunyx Code Intelligence {__version__}")
        print(f"Config: {default_config_path()}")
        print(f"Provider URL: {config.provider.base_url}")
        print(f"Model: {config.provider.model}")
        print(f"Memory DB: {Path(config.memory.database_path).expanduser()}")
        print("Authentication: not supported by this minimal local-first client")
        return

    if args.command == "history":
        from .memory import MemoryStore

        store = MemoryStore(config.memory.database_path)
        for item in store.recent(args.limit):
            print(f"[{item.role}] {item.content}\n")
        return

    if args.command == "check":
        try:
            results = run_quality_checks(Path(args.project), tuple(args.tools))
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            print(f"Check failed: {exc}", file=sys.stderr)
            raise SystemExit(2) from exc
        for result in results:
            if not result.available:
                status = "SKIP"
            elif result.returncode == 0:
                status = "PASS"
            else:
                status = "FAIL"
            print(f"{status} {result.name}")
            if result.output:
                print(result.output)
        if any(result.available and result.returncode != 0 for result in results):
            raise SystemExit(1)
        return

    if args.command == "ask":
        try:
            answer = CodingOrchestrator(config).ask(" ".join(args.prompt))
        except (ProviderError, OSError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        print(answer)


if __name__ == "__main__":
    main()
