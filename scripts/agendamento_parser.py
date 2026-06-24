"""Parser for `docs/agendamentos_ETL_legacy.txt`.

Each non-comment crontab line contains 1+ `python run.py --params +k v +k v ...`
invocations chained with `&&`. This module extracts each invocation as a dict
of params for downstream tools (shadow pipeline, validators).

Usage:
    from scripts.agendamento_parser import parse_agendamentos
    for entry in parse_agendamentos():
        print(entry)  # {'table': 'biMktNaz/cliente', 'truncate': 'True', ...}
"""

import re
from pathlib import Path
from typing import Iterator, Optional

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "docs" / "agendamentos_ETL_legacy.txt"

INVOCATION_RE = re.compile(r"run\.py\s+--params\s+((?:\+\S+\s+\S+\s*)+)")
PARAM_RE = re.compile(r"\+(\S+)\s+(\S+)")


def parse_line(line: str) -> Iterator[dict]:
    """Yield one dict per `run.py --params ...` invocation in the line."""
    for match in INVOCATION_RE.finditer(line):
        params_str = match.group(1)
        entry = {k: v for k, v in PARAM_RE.findall(params_str)}
        if "table" in entry:
            yield entry


def parse_agendamentos(path: Optional[Path] = None) -> Iterator[dict]:
    """Yield every entry from agendamentos file, deduped."""
    p = Path(path) if path else DEFAULT_PATH
    seen = set()
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        for entry in parse_line(line):
            key = (entry.get("table"), entry.get("process", "regular"), entry.get("days"), entry.get("currentDay"))
            if key in seen:
                continue
            seen.add(key)
            yield entry


if __name__ == "__main__":
    import json
    entries = list(parse_agendamentos())
    print(f"Total unique entries: {len(entries)}")
    for e in entries[:5]:
        print(json.dumps(e, ensure_ascii=False))
