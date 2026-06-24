"""Gap analysis: detect entities present in legacy but missing from YAML workspaces.

Usage:
    python scripts/diff_entities.py            # report only
    python scripts/diff_entities.py --backfill # report + create YAML stubs

Walks `legacy/entities/<workspace>/*.py`, AST-parses each Queryable subclass,
compares against `src/workspaces/<workspace>/entities/*.yml`, prints gaps.
With --backfill, generates YAML stubs (also copies SQL if found).
"""

import argparse
import ast
import shutil
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
LEGACY_ENTITIES = ROOT / "legacy" / "entities"
LEGACY_SQLS = ROOT / "legacy" / "sqls"
YAML_WORKSPACES = ROOT / "src" / "workspaces"

DB_ENUM_TO_NAME = {
    "PBSNAZARIADADOS": "PbsNazariaDados",
    "BIMKTNAZ": "biMktNaz",
    "NEWBIMKTNAZ": "biMktNaz",
    "SENIOR": "Senior",
    "BISENIOR": "biSenior",
    "BINAZARIA": "biNazaria",
    "FAKEDATABASE": "FakeDatabase",
}


def _str_node(node: ast.AST) -> Optional[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _list_strs(node: ast.AST) -> Optional[list]:
    if not isinstance(node, ast.List):
        return None
    out = []
    for el in node.elts:
        s = _str_node(el)
        if s is None:
            return None
        out.append(s)
    return out


def _enum_attr(node: ast.AST) -> Optional[str]:
    """Database.PBSNAZARIADADOS → 'PBSNAZARIADADOS'"""
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "Database":
        return node.attr
    return None


def parse_legacy_entity(path: Path) -> Optional[dict]:
    src = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        info = {"class": node.name, "name": None, "columns": None, "fromDB": None, "toDB": None}
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Assign):
                continue
            for tgt in sub.targets:
                if not (isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "self"):
                    continue
                attr = tgt.attr
                if attr == "name":
                    info["name"] = _str_node(sub.value)
                elif attr == "columns":
                    info["columns"] = _list_strs(sub.value)
                elif attr == "fromDB":
                    info["fromDB"] = _enum_attr(sub.value)
                elif attr == "toDB":
                    info["toDB"] = _enum_attr(sub.value)
        if info["name"]:
            return info
    return None


def list_legacy(workspace: str) -> dict:
    """Return {entity_name: meta} from legacy/entities/<workspace>."""
    out = {}
    ws_dir = LEGACY_ENTITIES / workspace
    if not ws_dir.is_dir():
        return out
    for py in ws_dir.glob("*.py"):
        if py.name == "__init__.py":
            continue
        meta = parse_legacy_entity(py)
        if meta and meta["name"]:
            meta["_path"] = py
            out[meta["name"]] = meta
    return out


def list_yaml(workspace: str) -> set:
    ws_dir = YAML_WORKSPACES / workspace / "entities"
    if not ws_dir.is_dir():
        return set()
    return {p.stem for p in ws_dir.glob("*.yml")}


def find_sql(entity_name: str, workspace: str) -> Optional[Path]:
    candidates = [
        LEGACY_SQLS / workspace / f"consulta_{entity_name}.sql",
        LEGACY_SQLS / f"consulta_{entity_name}.sql",
    ]
    for c in candidates:
        if c.is_file():
            return c
    return None


def gen_yaml(meta: dict, workspace: str) -> str:
    src_db = DB_ENUM_TO_NAME.get(meta["fromDB"], meta["fromDB"] or "?")
    tgt_db = DB_ENUM_TO_NAME.get(meta["toDB"], meta["toDB"] or "?")
    columns = meta["columns"] or []
    lines = [
        "$schema: ../../../../schemas/entity.json",
        f"name: {meta['name']}",
        f"target_table: {meta['name']}",
        f"source: {src_db}",
        f"target: {tgt_db}",
        "process_type: full",
        f"sql_file: consulta_{meta['name']}.sql",
        "columns:",
    ]
    lines.extend(f"  - {c}" for c in columns)
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backfill", action="store_true", help="generate YAML + copy SQL for gaps")
    parser.add_argument("--workspaces", nargs="*", default=["biMktNaz", "biNazaria", "biSenior"])
    args = parser.parse_args()

    total_gaps = 0
    for ws in args.workspaces:
        legacy = list_legacy(ws)
        yaml_set = list_yaml(ws)
        gaps = {name: meta for name, meta in legacy.items() if name not in yaml_set}
        print(f"\n=== {ws} ===")
        print(f"legacy entities: {len(legacy)}")
        print(f"yaml entities:   {len(yaml_set)}")
        print(f"gaps:            {len(gaps)}")
        if not gaps:
            continue
        for name, meta in sorted(gaps.items()):
            sql = find_sql(name, ws)
            sql_status = f"sql:{sql.relative_to(ROOT)}" if sql else "sql:MISSING"
            print(f"  - {name}  ({sql_status})")
            if args.backfill:
                yml_dir = YAML_WORKSPACES / ws / "entities"
                yml_dir.mkdir(parents=True, exist_ok=True)
                (yml_dir / f"{name}.yml").write_text(gen_yaml(meta, ws), encoding="utf-8")
                if sql:
                    sql_dir = YAML_WORKSPACES / ws / "sqls"
                    sql_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(sql, sql_dir / sql.name)
        total_gaps += len(gaps)

    print(f"\nTotal gaps: {total_gaps}")
    if args.backfill:
        print("Backfill complete. Review src/workspaces/<ws>/entities/*.yml and commit.")


if __name__ == "__main__":
    main()
