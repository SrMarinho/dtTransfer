# DataReplicator

Ferramenta ETL para replicação de dados entre múltiplas bases de dados. Extrai dados de SQL Server e Oracle e carrega em PostgreSQL, com suporte a agendamento, processamento paralelo e sincronização incremental.

**Replica 130+ entidades** entre 3 sistemas:

| Origem | Destino | Sistema |
|--------|---------|---------|
| SQL Server | PostgreSQL | biMktNaz |
| Oracle | PostgreSQL | biSenior |
| SQL Server | PostgreSQL | biNazaria |

**Recursos principais:**
- Sincronização completa ou incremental (dias/meses)
- Processamento em lote (até 50k linhas por ciclo)
- Multithreading para cargas paralelas
- Logging estruturado e alertas via Telegram
- SLA (Service Level Agreement) para monitorar freshness, duração e taxa de falha

---

## 🚀 Quick Start

### 1. Instale e Configure

```bash
# Clone o repositório
git clone <url> && cd biMktNaz

# Crie ambiente virtual e ative
python -m venv venv && source venv/bin/activate  # Linux/macOS
# ou: venv\Scripts\activate  # Windows

# Instale dependências
pip install -r requirements.txt

# Configure variáveis de ambiente
cp .env.example .env
# Edite .env com credenciais dos bancos
```

Detalhes: [Instalação & Configuração](docs/installation.md)

### 2. Execute um Job

```bash
# Sincronizar tabela completa
python run.py --params +table cliente +truncate True

# Sincronizar últimos 10 dias com 10 threads
python run.py --params +process nDaysAgo +table venda +days 10 +threads 10

# Ver logs
tail -f logs/2026/04/$(date +%d).log
```

Exemplos: [Como Usar](docs/usage.md)

### 3. Configure Agendamento

Adicione ao crontab (`crontab -e`):

```cron
CRON_TZ=America/Fortaleza

# Referências — 05:00 diariamente
0 5 * * * cd /opt/app && python run.py --params +table cliente +truncate True

# Transações — a cada 3 horas
0 0-21/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table venda +days 10 +threads 10

# Monitoramento — a cada 30 min
*/30 * * * * cd /opt/app && python bot/error_check.py
```

Detalhes: [Deployment & Agendamentos](docs/deployment.md)

---

## 📚 Documentação

| Tópico | Link |
|--------|------|
| **Arquitetura & Fluxo** | [architecture.md](docs/architecture.md) |
| **Instalação & .env** | [installation.md](docs/installation.md) |
| **Exemplos & Uso** | [usage.md](docs/usage.md) |
| **Processos ETL** | [processes.md](docs/processes.md) — RegularQuery, nDaysAgo, nMonthsAgo, PerUnit |
| **Deployment & Cron** | [deployment.md](docs/deployment.md) |
| **Monitoramento & Alertas** | [monitoring.md](docs/monitoring.md) — Telegram, error_check, SLA |
| **Plano de Implementação do SLA** | [plans/sla-implementation.md](docs/plans/sla-implementation.md) |

---

## 🔧 Componentes Principais

```
run.py                    Entry point
├── ModeFactory           CLI mode
├── ProcessFactory        nDaysAgo, RegularQuery, etc.
├── QueryableFactory      130+ tabelas/entidades
└── DatabaseFactory       Conexões SQL Server, Oracle, PostgreSQL

config/
├── databases/            Configurações de conexão
├── logger/               Logging estruturado, parser de erros
└── modes/                Modos de execução

processes/                4 estratégias ETL
├── regular_query.py      Sincronização completa
├── ndays_ago.py          Incremental por dias (multithreading)
├── nMonths_ago.py        Incremental por meses
└── per_unit.py           Por unidade/item individual

bot/
├── error_check.py        Resumo de erros → Telegram (30 min)
├── sla_check.py          Monitoramento de SLA → Telegram (30 min)
├── db.py                 SQLite para persistência
└── telegram.py           Cliente Telegram

entities/                 Definição de tabelas/entidades
├── biMktNaz/             ~48 tabelas
├── biNazaria/            ~4 tabelas
└── biSenior/             ~5 tabelas
```

---

## 💬 Telegram Notifications

Erros são automaticamente enviados para seu chat Telegram:

```
❌ dataReplicator — 2 erro(s) em 28/04/2026 10:00:02

• [a1b2c3] cliente - Connection timeout
• [a1b2c3] venda - ERRO: nulo na coluna "data"
```

**Configure:**
1. Crie bot: @BotFather → `/newbot`
2. Obtenha `TELEGRAM_BOT_TOKEN`
3. Crie chat/grupo privado e obtenha `TELEGRAM_CHAT_ID`
4. Adicione em `.env`
5. Teste: `python scripts/check_telegram.py`

---

## 📊 Monitoramento

### Logs

```bash
# Ver execuções de hoje
tail -50 logs/2026/04/28.log

# Buscar erros
grep "ERROR" logs/2026/04/28.log

# Tabela específica
grep "cliente" logs/2026/04/28.log
```

### Erros Recentes

```bash
# Todos os erros de hoje
python scripts/check_errors.py

# Entre 10:00 e 16:00
python scripts/check_errors.py --since 10:00 --until 16:00

# Outro dia
python scripts/check_errors.py --date 2026-04-27
```

### SLA (Service Level Agreement)

```bash
# Verificar se alguma tabela passou do SLA esperado
python bot/sla_check.py
```

Exemplo:
```
⚠️ SLA violations detected

🔴 cliente - FRESHNESS VIOLATED
  Last update: 48 horas atrás
  Expected: max 24h
```

Configure SLA esperado em `sla_config.yaml`.

---

## 🛠️ Development

### Adicionar Nova Tabela

1. Crie arquivo SQL em `sqls/biMktNaz/minha_tabela.sql`
2. Crie classe em `entities/biMktNaz/minha_tabela.py`
3. Registre em `factories/queryable_factory.py`
4. Teste: `python run.py --params +table minha_tabela +truncate True`

### Adicionar Novo Processo

1. Crie `processes/meu_processo.py` herdando de `Process`
2. Registre em `factories/process_factory.py`
3. Use: `python run.py --params +process meu_processo +table cliente`

---

## 📋 Requirements

- Python 3.9+
- SQL Server + ODBC Driver 18
- Oracle Instant Client (opcional)
- PostgreSQL client libraries

Veja [installation.md](docs/installation.md) para setup completo.

---

## 📝 Licença

MIT License — Copyright 2025 Hélio Rafael Miranda do Nascimento

---

## 📞 Suporte

Para questões, veja:
- [docs/](docs/) — documentação completa
- [agendamentos_ETL.txt](agendamentos_ETL.txt) — agendamentos em produção
- [.env.example](.env.example) — variáveis de ambiente
