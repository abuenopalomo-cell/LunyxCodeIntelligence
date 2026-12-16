from pathlib import Path

from lunyx_code_intelligence.memory import MemoryStore


def test_memory_add_recent_and_search(tmp_path: Path) -> None:
    store = MemoryStore(str(tmp_path / "memory.sqlite3"))
    store.add("user", "Help me structure a Python project")
    store.add("assistant", "Use a src layout and tests")
    assert len(store.recent(2)) == 2
    matches = store.search("Python project")
    assert matches
    assert matches[0].role == "user"


def test_memory_rejects_invalid_role(tmp_path: Path) -> None:
    store = MemoryStore(str(tmp_path / "memory.sqlite3"))
    try:
        store.add("tool", "not allowed")
    except ValueError:
        pass
    else:
        raise AssertionError("invalid role should fail")
