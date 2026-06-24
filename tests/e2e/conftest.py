import pytest
from src.factories.entity_registry import EntityRegistry


@pytest.fixture(autouse=True)
def block_legacy_fallback(monkeypatch):
    def _fail(name, params):
        raise AssertionError(
            f"[NO-FALLBACK] '{name}' not in YAML registry — "
            "add entity definition under src/workspaces/"
        )
    monkeypatch.setattr(EntityRegistry, "_try_legacy", staticmethod(_fail))
