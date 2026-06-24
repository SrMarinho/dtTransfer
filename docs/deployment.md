# Deployment & Agendamentos

## Estrutura de Agendamentos

Agendamentos estão definidos em `agendamentos_ETL.txt` em formato crontab padrão.

**Timezone**: `America/Fortaleza`

## Padrões de Cron

### Sincronização Completa — Uma Vez ao Dia

```cron
# cliente — 05:00 diariamente
0 5 * * * cd /opt/app && python run.py --params +table cliente +truncate True
```

Use para tabelas pequenas que mudam completamente.

### Incrementos Horários — Picos de Tráfego

```cron
# venda — a cada 3 horas (00, 03, 06, ..., 21)
0 0-21/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table venda +days 10 +threads 10
```

Use para dados transacionais em horários de pico.

### Incrementos Noturnos — Baixa Concorrência

```cron
# venda — madrugada (00-07) a cada 3 horas com 60 dias
30 1-7/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table venda +days 60 +threads 10
```

Use para sincronizações pesadas durante a madrugada.

### Sincronização Mensal — Histórico

```cron
# vendas_imagem — 01:00 diariamente (sincroniza últimos 6 meses)
0 1 * * * cd /opt/app && python run.py --params +process nMonthsAgo +table vendas_imagem +months 6
```

### Por Unidade — Distribuído

```cron
# estoque — 03:00 diariamente, 19 unidades em série
0 3 * * * for u in {2..19}; do python run.py --params +process perUnit +table estoque +unit $u; done
```

### Execução Paralela em Lote

```cron
# cliente + produto + configurações (execute em paralelo)
0 5 * * * cd /opt/app && \
  python run.py --params +table cliente +truncate True & \
  python run.py --params +table produto +truncate True & \
  python run.py --params +table configuracoes_ol +truncate True & \
  wait
```

Use `&` para paralelismo e `wait` para sincronizar antes do fim.

## Exemplo Completo de Agendamentos_ETL.txt

```cron
CRON_TZ=America/Fortaleza

# ============== SISTEMA BIMKTNAZ ==============

# Referências — sincronização completa noturna
0 5 * * * cd /opt/app && python run.py --params +table cliente +truncate True
0 5 * * * cd /opt/app && python run.py --params +table produto +truncate True

# Transações — incrementais cada 3 horas
0 0-21/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table venda +days 10 +threads 10
0 0-21/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table notas_canceladas +days 10 +threads 10

# Madrugada — incremental com mais histórico
30 1-7/3 * * * cd /opt/app && python run.py --params +process nDaysAgo +table venda +days 60 +threads 10

# Pedidos — sempre frescos
*/6 * * * * cd /opt/app && python run.py --params +process nDaysAgo +table pedidos_vendas +days 11 +currentDay True

# Estoque — por unidade
0 3 * * * cd /opt/app && for u in {2..19}; do python run.py --params +process perUnit +table estoque +unit $u; done

# ============== SISTEMA BISENIOR ==============

# Histórico contábil — mensal
0 1 * * * cd /opt/app && python run.py --params +process nMonthsAgo +table f_folha_visao_contabil +months 12

# ============== MONITORAMENTO ==============

# Verificação de erros — a cada 30 min
*/30 * * * * cd /opt/app && python bot/error_check.py

# Verificação de SLA — a cada 30 min
*/30 * * * * cd /opt/app && python bot/sla_check.py
```

## Deploy em Produção

### 1. Preparar Servidor

```bash
cd /opt/app  # diretório da aplicação
git fetch origin
git checkout main
git pull origin main
```

### 2. Instalar Dependências (se houver mudanças)

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Verificar Arquivo `.env`

```bash
# Confirme que existe e está com as credenciais corretas
cat .env | head -20
```

### 4. Adicionar Agendamentos ao Crontab

```bash
# Fazer backup do crontab atual
crontab -l > /tmp/crontab.backup

# Adicionar novos agendamentos
crontab -e
# ... colar conteúdo de agendamentos_ETL.txt
```

### 5. Verificar Crontab

```bash
crontab -l | grep "python run.py" | wc -l
# Deve retornar número > 0
```

## Monitoramento em Produção

### Ver Execuções

```bash
# Último dia
tail -100 logs/2026/04/20260428.log

# Erros dos últimos 30 min
grep "ERROR" logs/2026/04/20260428.log | tail -20
```

### Telegram Automático

Se `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID` estão configurados, erros são enviados automaticamente a cada 30 min.

### Verificar Última Execução

```bash
# Último erro
grep "ERROR" logs/2026/04/20260428.log | tail -1

# Última tabela sincronizada com sucesso
grep "Processo finalizado" logs/2026/04/20260428.log | tail -1
```

## Troubleshooting

### Cron não executou

```bash
# Ver logs do cron
sudo tail -50 /var/log/syslog | grep CRON

# Confirmar que Python está no PATH
which python
# ou
/full/path/to/python --version
```

### Cron executa mas Python não encontra módulos

Use o caminho completo do venv:

```cron
0 5 * * * /opt/app/venv/bin/python /opt/app/run.py --params +table cliente +truncate True
```

### Cron executa mas `.env` não é carregado

Carregue explicitamente:

```cron
0 5 * * * source ~/.bashrc && cd /opt/app && python run.py --params +table cliente +truncate True
```

### Múltiplas execuções travam SQLite (bot.db)

SQLite usa WAL (Write-Ahead Logging) para múltiplos escritores. Se ainda houver contenção:

```bash
# Ver se há locks
lsof | grep "bot.db"

# Remover locks órfãos (com cuidado)
rm .local/bot.db-wal .local/bot.db-shm 2>/dev/null
```

## Performance em Produção

### Balanceamento de Carga

Distribua execuções em horários diferentes:

```
00:00  → cliente, produto
03:00  → venda incremental (60 dias)
06:00  → pedidos_vendas
09:00  → estoque (por unidade)
12:00  → notas_canceladas
15:00  → nMonthsAgo jobs
```

### Monitoramento de CPU/RAM

```bash
# Ver processo em execução
ps aux | grep "python run.py"

# Ver consumo de memória
top -p $(pgrep -f "python run.py")
```

Tipicamente: 200-400 MB RAM por execução.

### Tuning de Threads

Se CPU está subutilizada:

```cron
# De 10 para 15 threads
0 0-21/3 * * * python run.py --params +process nDaysAgo +table venda +days 10 +threads 15
```

Se há contenção de banco de dados:

```cron
# De 10 para 5 threads
0 0-21/3 * * * python run.py --params +process nDaysAgo +table venda +days 10 +threads 5
```

## Atualizações

Quando houver updates no repositório:

```bash
cd /opt/app
git pull origin main

# Se há mudanças em requirements.txt
pip install -r requirements.txt

# Restart de cron (geralmente automático)
crontab -e
# validar agendamentos_ETL.txt se houver mudanças
```
