"""Validate column ORDER of new-engine YAML entities against the legacy classes.

Column order is positional: the SQL projection, the YAML `columns:` list and the
target table must line up. A reordered YAML silently writes values into the wrong
columns. This script compares each YAML `columns:` list against the matching
legacy `self.columns = [...]` list and flags any divergence.

No database access — pure static comparison of source files.

Statuses:
  SAME        identical order
  ORDER_DIFF  same column set, different order   <-- the dangerous bug
  SET_DIFF    different columns (missing/extra)
  NO_LEGACY   YAML entity with no legacy match
  NO_YAML     legacy entity with no YAML match

Usage:
    python scripts/validate_column_order.py            # all entities
    python scripts/validate_column_order.py --only acordos_comerciais,cliente
"""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
from pathlib import Path
from typing import Optional

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKSPACES_DIR = ROOT / "src" / "workspaces"

# Source of truth for legacy column order lives on the `main` branch under
# `entities/` — the in-tree `legacy/entities/` copy on this branch is stale.
LEGACY_REF = "main"
LEGACY_DIR_IN_REF = "entities"

_COLUMNS_RE = re.compile(r"self\.columns\s*=\s*(\[.*?\])", re.DOTALL)
_NAME_RE = re.compile(r"self\.name\s*=\s*['\"]([^'\"]+)['\"]")


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def _legacy_columns(ref: str = LEGACY_REF, src_dir: str = LEGACY_DIR_IN_REF) -> dict[str, list[str]]:
    """name -> ordered column list, from <ref>:<src_dir>/**/*.py (default main:entities)."""
    out: dict[str, list[str]] = {}
    paths = [p for p in _git("ls-tree", "-r", ref, "--name-only", f"{src_dir}/").splitlines()
             if p.endswith(".py") and not p.endswith("__init__.py")]
    for path in paths:
        text = _git("show", f"{ref}:{path}")
        m = _COLUMNS_RE.search(text)
        if not m:
            continue
        try:
            cols = ast.literal_eval(m.group(1))
        except Exception:
            continue
        if not isinstance(cols, list):
            continue
        name_m = _NAME_RE.search(text)
        name = name_m.group(1) if name_m else Path(path).stem
        out[name] = [str(c) for c in cols]
    return out


def _yaml_columns() -> dict[str, tuple[str, list[str]]]:
    """name -> (yaml_path, ordered column list)."""
    out: dict[str, tuple[str, list[str]]] = {}
    for yml in WORKSPACES_DIR.rglob("entities/*.yml"):
        try:
            data = yaml.safe_load(yml.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        name = data.get("name") or yml.stem
        cols = data.get("columns") or []
        if isinstance(cols, list):
            out[name] = (str(yml.relative_to(ROOT)), [str(c) for c in cols])
    return out


def compare(only: Optional[set[str]] = None) -> list[dict]:
    legacy = _legacy_columns()
    yamls = _yaml_columns()
    results = []

    names = set(legacy) | set(yamls)
    for name in sorted(names):
        if only is not None and name not in only:
            continue
        lcols = legacy.get(name)
        ycols_entry = yamls.get(name)

        if ycols_entry is None:
            results.append({"name": name, "status": "NO_YAML", "path": "", "detail": ""})
            continue
        path, ycols = ycols_entry
        if lcols is None:
            results.append({"name": name, "status": "NO_LEGACY", "path": path, "detail": ""})
            continue

        if lcols == ycols:
            results.append({"name": name, "status": "SAME", "path": path, "detail": ""})
        elif set(lcols) == set(ycols):
            diffs = [
                f"pos {i}: yaml='{y}' legacy='{l}'"
                for i, (y, l) in enumerate(zip(ycols, lcols))
                if y != l
            ]
            results.append({"name": name, "status": "ORDER_DIFF", "path": path,
                            "detail": "; ".join(diffs[:8])})
        else:
            missing = [c for c in lcols if c not in ycols]
            extra = [c for c in ycols if c not in lcols]
            detail = ""
            if missing:
                detail += f"missing in yaml: {missing[:8]} "
            if extra:
                detail += f"extra in yaml: {extra[:8]}"
            results.append({"name": name, "status": "SET_DIFF", "path": path,
                            "detail": detail.strip()})
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated entity names")
    ap.add_argument("--all", action="store_true", help="also print SAME entries")
    args = ap.parse_args()
    only = {t.strip() for t in args.only.split(",") if t.strip()} if args.only else None

    results = compare(only)
    from collections import Counter
    counts = Counter(r["status"] for r in results)

    order = ["ORDER_DIFF", "SET_DIFF", "NO_YAML", "NO_LEGACY", "SAME"]
    print("=== column-order validation: new YAML vs legacy ===")
    for st in order:
        print(f"  {st}: {counts.get(st, 0)}")
    print()

    problem = False
    for st in ["ORDER_DIFF", "SET_DIFF", "NO_YAML", "NO_LEGACY"]:
        rows = [r for r in results if r["status"] == st]
        if not rows:
            continue
        if st in ("ORDER_DIFF", "SET_DIFF"):
            problem = True
        print(f"--- {st} ({len(rows)}) ---")
        for r in rows:
            line = f"  {r['name']}"
            if r["path"]:
                line += f"  ({r['path']})"
            print(line)
            if r["detail"]:
                print(f"      {r['detail']}")
        print()

    if args.all:
        same = [r for r in results if r["status"] == "SAME"]
        print(f"--- SAME ({len(same)}) ---")
        for r in same:
            print(f"  {r['name']}")

    # exit non-zero only on dangerous order/set divergence
    return 1 if problem else 0


if __name__ == "__main__":
    raise SystemExit(main())
