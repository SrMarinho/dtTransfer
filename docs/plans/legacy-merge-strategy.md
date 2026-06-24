# Estratégia de Mesclagem: Legacy ↔ Engine (com Shadow Mode)

## Contexto

A `main` mantém a arquitetura **legacy** (argparse, `entities/biMktNaz/*.py`, `factories/queryable_factory.py`, `processes/`, `config/`). A `feat/entity-fixes-and-migration` introduz um **engine declarativo** (typer CLI, YAML workspaces em `src/workspaces/`, Dagster orchestration, Alembic migrations por workspace).

Status atual:
- `main`: ~210 entidades Python legacy + agendamentos cron em produção
- `feat/entity-fixes-and-migration`: ~196 entidades YAML + 50 commits
- **Gap**: ~14 entidades existem só no legacy

Objetivo: convergir as duas em um único histórico onde o **engine novo é o padrão** e o **legacy é fallback transparente**, permitindo migração gradual sem quebrar produção. Validação via **shadow mode** (legacy e novo executam em paralelo, comparam outputs, nenhum commita). Quando 100% verde por 1 semana, remover legacy num único commit.

Trabalho ocorre na branch isolada `feat/legacy-merge`. `main` fica intocada até o merge final.

---

## Fase 0 — Squash da branch engine

50 commits → ~5 commits semânticos via `git rebase -i main`.

Agrupamento sugerido:
1. `feat: modular src/ architecture and CLI typer migration`
2. `feat: declarative workspace engine with YAML entities`
3. `feat: dagster orchestration with dynamic assets`
4. `feat: per-workspace alembic migrations`
5. `feat: migrate all legacy Python entities to YAML + column fixes`

```bash
git checkout feat/entity-fixes-and-migration
git rebase -i main
git push --force-with-lease origin feat/entity-fixes-and-migration
```

---

## Fase 1 — Reorganização legacy + bring-in engine

Branch nova `feat/legacy-merge` partindo de `main`:

```bash
git checkout main && git pull
git checkout -b feat/legacy-merge
```

**1.1 Mover legacy intacto para `legacy/`:**
- `entities/` → `legacy/entities/`
- `factories/` → `legacy/factories/`
- `processes/` → `legacy/processes/`
- `config/` → `legacy/config/`
- `bot/` → `legacy/bot/`
- `sqls/` → `legacy/sqls/`
- `scripts/` → `legacy/scripts/`
- `run.py` (legacy) → `legacy/run.py`

Refactor de imports em massa (`sed -i 's|^from entities|from legacy.entities|g'` etc.). Lógica intacta. Commit: `chore: move legacy code into legacy/ namespace`.

**1.2 Trazer engine** (após Fase 0 squashed):
```bash
git merge feat/entity-fixes-and-migration  # resolver conflitos: ficar com legacy/ separado e src/ do engine
```

Resultado esperado no working tree:
```
data_replicator/
├── legacy/
│   ├── entities/biMktNaz/*.py
│   ├── factories/queryable_factory.py
│   ├── processes/
│   ├── config/
│   ├── bot/
│   ├── sqls/biMktNaz/
│   ├── scripts/
│   └── run.py
├── src/
│   ├── workspaces/biMktNaz/entities/*.yml
│   ├── core/
│   ├── engine/
│   ├── factories/entity_registry.py
│   ├── processes/
│   ├── interfaces/cli/
│   └── scripts/
├── docs/
├── schemas/
├── tests/
├── orchestration/
├── pyproject.toml
└── run.py  ← novo (typer + fallback dispatcher)
```

---

## Fase 2 — Camada de fallback

**2.1 CLI dispatcher** (`run.py`):

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Detecta sintaxe legacy (argparse style) e roteia
if "--params" in sys.argv:
    print("[FALLBACK] sintaxe legacy detectada — executando via legacy/run.py", flush=True)
    from legacy.run import main as legacy_main
    legacy_main()
    sys.exit(0)

# CLI nova (typer)
from src.engine.workspace.bootstrap import bootstrap
bootstrap()
from src.interfaces.cli.groups.workspace import app as workspace_app
# ... resto típico typer ...
app()
```

**2.2 EntityRegistry fallback** (`src/factories/entity_registry.py`):

```python
@staticmethod
def getInstance(queryName, params):
    if queryName in cls._workspace_entities:
        return cls._workspace_entities[queryName](params)
    if queryName in cls._entities:
        return cls._entities[queryName](params)
    # fallback legacy
    legacy_key = queryName.replace("biMktNaz/", "").replace("biSenior/", "")
    try:
        from legacy.factories.queryable_factory import QueryableFactory
        logger.warning(f"[FALLBACK] usando legacy para '{queryName}'")
        return QueryableFactory.getInstance(legacy_key, params)
    except (KeyError, ImportError):
        raise ValueError(f"{queryName} - Entidade não encontrada em nenhum sistema!")
```

---

## Fase 3 — Gap analysis e backfill

Script `scripts/diff_entities.py`:
1. Lista entidades em `legacy/entities/biMktNaz/*.py` (parse AST → name + columns)
2. Lista entidades em `src/workspaces/biMktNaz/entities/*.yml`
3. Diff → entidades faltantes no novo
4. Para cada faltante, gera stub YAML em `src/workspaces/biMktNaz/entities/<name>.yml` + copia SQL de `legacy/sqls/biMktNaz/`

Output: ~14 YAMLs novos. Commit: `feat: backfill missing entities from legacy`.

---

## Fase 4 — Query validator

Pré-check via dry-run da query real (não `INFORMATION_SCHEMA.TABLES`, porque entidades fazem JOIN).

`src/core/entity/query_validator.py`:

```python
def validate_query(entity, conn) -> tuple[bool, str]:
    sql = entity.get_sql()  # SQL com JOINs ou SELECT simples
    test_sql = f"SELECT 1 FROM ({sql}) AS t WHERE 1=0"
    try:
        cur = conn.cursor()
        cur.execute(test_sql)
        return True, "ok"
    except Exception as e:
        return False, str(e)[:200]
```

---

## Fase 5 — Shadow pipeline com relatório Telegram isolado

### 5.1 Logger dedicado de integração

`src/core/logger/integration_logger.py`:

```python
import logging
import os
from datetime import datetime

def get_integration_logger(run_hash: str) -> logging.Logger:
    log_dir = os.path.join("logs", "integration")
    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(log_dir, f"shadow_{run_hash}_{timestamp}.log")

    logger = logging.getLogger(f"integration.{run_hash}")
    logger.propagate = False  # CRÍTICO: não toca DataReplicator logger
    logger.setLevel(logging.DEBUG)

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    logger.addHandler(fh)

    sh = logging.StreamHandler()
    sh.setLevel(logging.INFO)
    logger.addHandler(sh)

    return logger
```

### 5.2 LoggerSilencer

`src/core/logger/silencer.py`:

```python
import logging

class LoggerSilencer:
    def __enter__(self):
        self.logger = logging.getLogger("DataReplicator")
        self.original_level = self.logger.level
        self.original_handlers = list(self.logger.handlers)
        self.logger.handlers = []
        self.logger.setLevel(logging.CRITICAL + 1)
        return self
    def __exit__(self, *args):
        self.logger.setLevel(self.original_level)
        self.logger.handlers = self.original_handlers
```

### 5.3 Agendamento parser

`scripts/agendamento_parser.py`:

```python
import re
from pathlib import Path

LINE_RE = re.compile(r'\+(\w+)\s+([^\s+]+)')

def parse_agendamentos(path="docs/agendamentos_ETL.txt"):
    """Yields dict per active cron line: {table, process, truncate, days, threads, currentDay}"""
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "run.py" not in line:
            continue
        params = dict(LINE_RE.findall(line))
        if "table" not in params:
            continue
        yield params
```

### 5.4 Shadow pipeline

`scripts/run_shadow_pipeline.py`:

Fluxo por entrada do agendamento:

1. Parse → params (`table`, `process`, `truncate`, ...)
2. Resolve entidade nas duas arquiteturas:
   - legacy: `legacy.factories.queryable_factory.QueryableFactory.getInstance(table.replace("biMktNaz/",""), params)`
   - novo: `src.factories.entity_registry.EntityRegistry.getInstance(table, params)`
3. Pré-check `validate_query(entity, conn_source)` em ambos. Falha em ambos → `BOTH_FAIL`. Falha em um → `LEGACY_ONLY` ou `NEW_ONLY` (executa só o que passou). Sucesso em ambos → continua.
4. Para cada branch (legacy + novo), dentro de `with LoggerSilencer():`:
   - `conn_target.autocommit = False`
   - Instancia processo (`FullQuery` ou `IncrementalQuery` conforme `process`)
   - Executa
   - Captura `rows`, `columns`, `duration`, `sample_hash` (3 primeiras linhas hashed)
   - `conn_target.rollback()` — nunca commita
5. Diff:
   - row count match? (delta ≤ 0.1%)
   - columns set + ordem
   - sample hash
   - status: `MATCH` / `DIFF` / `LEGACY_ONLY` / `NEW_ONLY` / `BOTH_FAIL` / `SKIP`
6. Append no integration_logger.

### 5.5 Telegram report (single message)

Ao fim do loop:

```python
from src.core.logger.telegram_handler import send_telegram

def build_report(results):
    counts = Counter(r.status for r in results)
    lines = [
        f"🧪 <b>Shadow Run Report</b> — {datetime.now():%Y-%m-%d %H:%M}",
        "━━━━━━━━━━━━━━━━━━━━━━━",
        f"📊 Total: {len(results)}",
        f"✅ MATCH: {counts['MATCH']}",
        f"🟠 DIFF: {counts['DIFF']}",
        f"🔵 LEGACY_ONLY: {counts['LEGACY_ONLY']}",
        f"🟣 NEW_ONLY: {counts['NEW_ONLY']}",
        f"⚠️ SKIP: {counts['SKIP']}",
        f"❌ BOTH_FAIL: {counts['BOTH_FAIL']}",
        f"⏱ Duração: {total_duration}",
        "",
    ]
    # Sections: DIFF, LEGACY_ONLY, NEW_ONLY, BOTH_FAIL, SKIP, MATCH (top slowest)
    ...
    return "\n".join(lines)

token = os.getenv("TELEGRAM_BOT_TOKEN")
chat_id = os.getenv("TELEGRAM_CHAT_ID")
send_telegram(token, chat_id, build_report(results), parse_mode="HTML")
```

### 5.6 Garantia de isolamento do `check_errors`

`scripts/check_errors.py` (`src/scripts/check_errors.py:11`) usa `error_parser.get_log_path(date)` (`src/core/logger/error_parser.py:14`) que aponta para `logs/YYYY/MM/YYYYMMDD.log`. Logger de integração escreve em `logs/integration/`. Separação por path basta — **não tocar em `error_parser.py` nem `check_errors.py`**.

---

## Fase 6 — Remoção do legacy

Critério: relatório shadow com 0 `DIFF` + 0 `LEGACY_ONLY` + 0 `BOTH_FAIL` por 1 semana de produção paralela. Telegram com warning `[FALLBACK]` zerado.

```bash
git rm -r legacy/
# editar run.py — remover bloco if "--params"
# editar entity_registry.py — remover bloco try legacy
git commit -m "chore: remove legacy fallback after full migration"
```

---

## Arquivos a criar/modificar

| Arquivo | Tipo | Mudança |
|---------|------|---------|
| `legacy/` | mover | tudo da arquitetura antiga |
| `run.py` | substituir | typer + fallback dispatcher |
| `src/factories/entity_registry.py` | editar | fallback para legacy registry |
| `src/processes/full_query.py` | editar | aceitar `conn` externo opcional |
| `src/core/entity/query_validator.py` | novo | dry-run via `SELECT 1 FROM (sql) WHERE 1=0` |
| `src/core/logger/integration_logger.py` | novo | logger isolado em `logs/integration/` |
| `src/core/logger/silencer.py` | novo | context manager para silenciar logger raiz |
| `scripts/diff_entities.py` | novo | gap analysis + stub YAML |
| `scripts/agendamento_parser.py` | novo | parser do `agendamentos_ETL.txt` |
| `scripts/run_shadow_pipeline.py` | novo | orquestrador shadow + Telegram report |
| `src/core/logger/error_parser.py` | nada | separação por path basta |
| `src/scripts/check_errors.py` | nada | só lê `logs/YYYY/MM/` |

---

## Verificação end-to-end

```bash
# 1. CLI legacy continua funcionando
python run.py --params +table biMktNaz/cliente +truncate True
# → "[FALLBACK] sintaxe legacy detectada..."

# 2. CLI novo
python run.py load full -t cliente -w biMktNaz

# 3. Gap análise
python scripts/diff_entities.py
# → "N entidades faltando: ..."

# 4. Shadow pipeline com TODOS os agendamentos
python scripts/run_shadow_pipeline.py

# 5. Confere que NADA poluiu log diário
grep -c "ERROR" logs/$(date +%Y)/$(date +%m)/$(date +%Y%m%d).log
# → mesmo número de antes

# 6. Confere log dedicado existe
ls logs/integration/
# → shadow_<hash>_<timestamp>.log

# 7. check_errors do dia — não lista pipeline
python scripts/check_errors.py

# 8. Telegram: UMA mensagem (ou poucos chunks), não N alertas live

# 9. Tabelas de produção intactas
psql -h biMktNaz -c "SELECT MAX(reg_log_inclusao) FROM cliente"
# → mesmo valor de antes

# 10. Testes existentes
pytest tests/
```

---

## Estrutura do relatório Telegram (HTML)

```
🧪 <b>Shadow Run Report</b> — 2026-05-07 11:43
━━━━━━━━━━━━━━━━━━━━━━━
📊 Total: 210
✅ MATCH: 178
🟠 DIFF: 6
🔵 LEGACY_ONLY: 2
🟣 NEW_ONLY: 1
⚠️ SKIP: 14
❌ BOTH_FAIL: 9
⏱ Duração: 6m 12s (legacy: 3m 1s · new: 3m 11s)

━━━ 🟠 DIFF (6) ━━━
🔴 <b>vendas_imagem</b>
   legacy: 14,203 rows · 4 cols
   new:    14,203 rows · 5 cols (+ margem)

━━━ 🔵 LEGACY_ONLY (2) ━━━
• base_segregado · 1,204 rows
   ↳ entidade não existe no novo engine

━━━ 🟣 NEW_ONLY (1) ━━━
• grupos_economicos_entidades_marcas · 1,151 rows

━━━ ❌ BOTH_FAIL (9) ━━━
🔴 <b>acordos_comerciais_sellouts_produtos_fabricas</b>
   legacy: source table missing
   new:    source table missing

━━━ ⚠️ SKIP (14) ━━━
• <b>X</b> — query dry-run failed: ...

━━━ ✅ MATCH amostra (top 5 lentas) ━━━
• cliente — 12,453 rows · legacy 0.8s · new 0.7s
```

---

## Ordem de execução

1. Fase 0 (squash branch engine) → push --force-with-lease
2. Branch `feat/legacy-merge` from main
3. Fase 1.1 (legacy reorg) → commit
4. Fase 1.2 (merge engine) → resolver conflitos → commit
5. Fase 2 (CLI + registry fallback) → commit
6. Fase 3 (gap analysis) → commit
7. Fase 4 (query validator) → commit
8. Fase 5 (shadow pipeline) → commit
9. Rodar shadow pipeline e iterar até 0 DIFF/0 BOTH_FAIL
10. PR `feat/legacy-merge` → `main`, squash merge
11. Operar 1 semana monitorando Telegram + `[FALLBACK]` warnings
12. Fase 6: PR final removendo legacy
