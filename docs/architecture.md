# Arquitetura

## Visão Geral

O DataReplicator replica mais de 130 entidades de dados entre 3 sistemas:

| Fonte       | Destino       | Sistema      | Tabelas |
|-------------|---------------|--------------|---------|
| SQL Server  | PostgreSQL    | biMktNaz     | ~48     |
| Oracle      | PostgreSQL    | biSenior     | ~5      |
| SQL Server  | PostgreSQL    | biNazaria    | ~4      |

## Fluxo de Execução

```
┌────────────────────────────────────────────────────────────┐
│ run.py                                                     │
│  ├─ gera run_hash (identificador único da execução)       │
│  └─ registra: "run={hash} table={nome} process={tipo}"    │
└────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────┐
│ ModeFactory                                                │
│  └─ instancia CLI (modo de execução)                      │
└────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────┐
│ ProcessFactory                                             │
│  └─ instancia: RegularQuery | nDaysAgo | nMonthsAgo       │
│                | PerUnit                                  │
└────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────┐
│ QueryableFactory                                           │
│  └─ instancia a entidade alvo (ex: cliente, venda)        │
│     ├─ origem (SQL Server / Oracle)                       │
│     └─ destino (PostgreSQL)                               │
└────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────┐
│ Execução do Processo ETL                                  │
│  ├─ Query origem: extrai dados com filtros opcionais      │
│  ├─ Transformação: cleanup, encoding, null handling       │
│  ├─ Truncate (opcional): limpa tabela destino             │
│  └─ Insert via PostgreSQL COPY: carrega dados em lote     │
└────────────────────────────────────────────────────────────┘
```

## Componentes Principais

### `run.py`
Ponto de entrada. Parseia argumentos `+chave valor`, gera `run_hash` e orquestra a execução.

### Factories
Padrão Factory para instanciar componentes:
- **ModeFactory**: tipos de execução (CLI, API, scheduled)
- **ProcessFactory**: tipos de processo ETL
- **QueryableFactory**: mapeamento de 130+ entidades
- **DatabaseFactory**: conexões aos bancos

### Processes (`processes/`)
Cada um herda de `Process` abstrato e implementa a lógica de extração e transformação:
- **RegularQuery**: sincronização completa
- **nDaysAgo**: incremental por dias com multithreading
- **nMonthsAgo**: incremental por meses
- **PerUnit**: sincronização por registro individual

### Entities (`entities/`)
Classe base `Queryable` com lógica de insert/truncate. Subclasses por sistema:
- `biMktNaz/` — 48 tabelas
- `biNazaria/` — 4 tabelas
- `biSenior/` — ~5 tabelas

Cada entidade define:
- `getQuery()` — SQL de extração (templates: `REPLACE_START_DATE`, `REPLACE_END_DATE`)
- `getColumns()` — estrutura da tabela
- `fromDriver`, `toDriver` — conexões origem/destino

### Database Connections (`config/databases/`)
Drivers especializados:
- **SQLServerConnection** — `pyodbc`
- **OracleConnection** — `oracledb`
- **PostgresConnection** — `psycopg2`

### Logging (`config/logger/`)
- **StandardLogger**: arquivo diário em `logs/YYYY/MM/YYYYMMDD.log`
- **ErrorParser**: extrai erros dos logs para relatórios
- **RunContext**: gerencia `run_hash` por execução

## Processamento em Lote

Cada execução processa em chunks de até **50.000 registros**:

```python
while True:
    rows = cursor.fetchmany(50000)
    if not rows:
        break
    table.insert(rows)  # PostgreSQL COPY
```

Isso balanceia memória e velocidade.

## Multithreading

Processo `nDaysAgo` com múltiplas threads (padrão: 4):

```
dia 1 →  thread 1  ┐
dia 2 →  thread 2  ├─► INSERT paralelo
dia 3 →  thread 3  ┤
dia 4 →  thread 4  ┘
```

**Constraint**: SQLite (bot.db) usa WAL, mas PostgreSQL já gerencia concorrência naturalmente.

## Sincronização Incremental

Tabelas com muitos dados usam templates SQL:

```sql
SELECT * FROM vendas
WHERE data_venda >= '{{REPLACE_START_DATE}}'
  AND data_venda <  '{{REPLACE_END_DATE}}'
```

Processo substitui templates em runtime com base em `+days`, `+months`, `+currentDay`.

## Mapeamento de Entidades

**Factory Pattern**: `QueryableFactory.getInstance(table_name, params)` retorna a instância correta.

Registro em `factories/queryable_factory.py`:
```python
{
    'cliente': Cliente(),
    'venda': Venda(),
    'pedidos_vendas': PedidosVendas(),
    # ... 130+ entidades
}
```

Permite adicionar novas tabelas sem modificar `run.py`.
