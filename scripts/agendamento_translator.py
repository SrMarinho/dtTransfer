"""Translate the legacy crontab into new-engine `run.py load ...` syntax.

Legacy lines call `python run.py --params +process P +table T ...`, which the
entry point routes to the legacy fallback. This module rewrites each invocation
to the typer `load` syntax (`run.py load full|incremental|monthly|unit ...`),
preserving the cron schedule, the `cd`/`source` prefix and `&&` chaining.

Used for the canary cutover: translate a single line, swap it in the crontab,
leave the rest on legacy syntax.

    from scripts.agendamento_translator import translate_line, translate_file
    print(translate_line(legacy_line))          # one rewritten crontab line
    print(translate_file())                      # whole file, comments preserved
"""

import re
from pathlib import Path
from typing import Callable, List, Optional

from scripts.agendamento_parser import parse_line

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "docs" / "agendamentos_ETL_legacy.txt"

# matches a full `python ... run.py --params +k v +k v ...` invocation
_INVOCATION_RE = re.compile(r"(\S*python\S*\s+run\.py\s+--params\s+(?:\+\S+\s+\S+\s*)+)")

TableResolver = Callable[[str], str]


def _identity(table: str) -> str:
    return table


def _truthy(v: Optional[str]) -> bool:
    return str(v).strip().lower() == "true"


def translate_params(entry: dict, resolve: TableResolver = _identity) -> List[str]:
    """Translate one parsed legacy param dict to new-engine `load ...` args."""
    table = resolve(entry["table"])
    process = entry.get("process", "regular")

    if process in ("regular", None):
        args = ["load", "full", "--table", table]
        if _truthy(entry.get("truncate")):
            args.append("--truncate")
        return args

    if process == "nDaysAgo":
        args = ["load", "incremental", "--table", table]
        if "days" in entry:
            args += ["--days", str(entry["days"])]
        if "threads" in entry:
            args += ["--threads", str(entry["threads"])]
        if _truthy(entry.get("currentDay")):
            args.append("--current-day")
        if _truthy(entry.get("truncate")):
            args.append("--truncate")
        if _truthy(entry.get("full")):
            args.append("--full")
        return args

    if process == "nMonthsAgo":
        args = ["load", "monthly", "--table", table]
        if "months" in entry:
            args += ["--months", str(entry["months"])]
        if "method" in entry:
            args += ["--method", entry["method"]]
        if _truthy(entry.get("truncate")):
            args.append("--truncate")
        return args

    if process == "perUnit":
        args = ["load", "unit", "--table", table]
        if "unit" in entry:
            args += ["--unit", str(entry["unit"])]
        return args

    raise ValueError(f"process '{process}' has no `load` equivalent (table={entry['table']})")


def translate_line(line: str, resolve: TableResolver = _identity) -> str:
    """Rewrite every legacy invocation in a crontab line, keeping the rest intact."""

    def _sub(m: re.Match) -> str:
        invocation = m.group(1)
        # python binary path precedes ` run.py`
        py = invocation.split("run.py", 1)[0].strip()
        entries = list(parse_line(invocation))
        if not entries:
            return invocation
        new_args = translate_params(entries[0], resolve)
        return f"{py} run.py " + " ".join(new_args)

    return _INVOCATION_RE.sub(_sub, line)


def translate_file(path: Optional[Path] = None, resolve: TableResolver = _identity) -> str:
    """Translate the whole crontab file; comments and blank lines are preserved."""
    p = Path(path) if path else DEFAULT_PATH
    out = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "--params" not in line:
            out.append(line)
        else:
            out.append(translate_line(line, resolve))
    return "\n".join(out)


def _registry_resolver() -> TableResolver:
    """Resolver that maps a bare table name to its `workspace/table` key.

    Falls back to the bare name when ambiguous or unknown (caller should review).
    """
    try:
        from src.engine.workspace.bootstrap import bootstrap
        bootstrap()
        from src.factories.entity_registry import EntityRegistry
        by_bare: dict = {}
        for key in EntityRegistry.valid_tables():
            bare = key.split("/", 1)[1] if "/" in key else key
            by_bare.setdefault(bare, []).append(key)
    except Exception:
        return _identity

    def resolve(table: str) -> str:
        if "/" in table:
            return table
        hits = by_bare.get(table, [])
        return hits[0] if len(hits) == 1 else table

    return resolve


if __name__ == "__main__":
    print(translate_file(resolve=_registry_resolver()))
