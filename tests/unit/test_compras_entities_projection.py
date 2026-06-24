"""Unit tests: YAML columns of the new compras-report entities are all
projected (aliased) by their source SQL. Pure file parsing, no DB."""

import re
from pathlib import Path

import pytest
import yaml

WS = Path(__file__).resolve().parents[2] / "src" / "workspaces" / "biMktNaz"

NEW_ENTITIES = [
    "entidades",
    "nf_compra_totais",
    "nf_compra_parcelas",
    "pedidos_compras_parcelas",
    "compradores",
    "operacoes_fiscais",
    "tipos_operacoes",
    "nf_compra_divergencias_entrada",
]

_ALIAS_RE = re.compile(r"\bAS\s+([a-zA-Z_][a-zA-Z0-9_]*)", re.IGNORECASE)


def _sql_aliases(name: str) -> set[str]:
    sql = (WS / "sqls" / f"consulta_{name}.sql").read_text(encoding="utf-8")
    return {m.group(1).lower() for m in _ALIAS_RE.finditer(sql)}


def _yaml_columns(name: str) -> list[str]:
    spec = yaml.safe_load((WS / "entities" / f"{name}.yml").read_text(encoding="utf-8"))
    return [c.lower() for c in spec["columns"]]


@pytest.mark.parametrize("name", NEW_ENTITIES)
def test_yaml_columns_are_projected_by_sql(name):
    aliases = _sql_aliases(name)
    missing = [c for c in _yaml_columns(name) if c not in aliases]
    assert not missing, f"{name}: YAML columns not aliased in SQL: {missing}"


@pytest.mark.parametrize("name", NEW_ENTITIES)
def test_entity_metadata_consistent(name):
    spec = yaml.safe_load((WS / "entities" / f"{name}.yml").read_text(encoding="utf-8"))
    assert spec["name"] == name
    assert spec["target_table"] == name
    assert spec["sql_file"] == f"consulta_{name}.sql"
    assert spec["process_type"] == "full"
    assert spec["columns"], f"{name}: empty columns"


@pytest.mark.parametrize("name", NEW_ENTITIES)
def test_timestamp_columns_not_replicated(name):
    """created_at/updated_at must be DB-managed, never projected/inserted."""
    cols = _yaml_columns(name)
    assert "created_at" not in cols
    assert "updated_at" not in cols
