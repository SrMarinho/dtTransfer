# Como Usar

## Executando o ETL

Formato geral:

```bash
python run.py --params +chave1 valor1 +chave2 valor2 ...
```

## Parâmetros

| Parâmetro    | Tipo      | Padrão       | Descrição |
|--------------|-----------|--------------|-----------|
| `+table`     | string    | *obrigatório* | Nome da tabela/entidade a replicar |
| `+process`   | string    | `regular`    | Tipo de processo: `regular`, `nDaysAgo`, `nMonthsAgo`, `perUnit` |
| `+truncate`  | bool      | `False`      | Truncar tabela destino antes de inserir |
| `+days`      | int       | —            | Para `nDaysAgo`: quantos dias atrás sincronizar |
| `+months`    | int       | —            | Para `nMonthsAgo`: quantos meses atrás sincronizar |
| `+currentDay`| bool      | `False`      | Incluir o dia atual na sincronização |
| `+threads`   | int       | 4            | Número de threads (apenas `nDaysAgo`) |
| `+unit`      | int       | —            | Para `perUnit`: ID da unidade a sincronizar |

## Exemplos

### Sincronização Completa

Replicate todos os registros e trunca antes:

```bash
python run.py --params +table cliente +truncate True
```

**Use para**: tabelas pequenas, referências, configurações.

### Sincronização Incremental — Últimos N Dias

Sincroniza apenas registros dos últimos 10 dias com 10 threads paralelas:

```bash
python run.py --params +process nDaysAgo +table venda +days 10 +threads 10
```

**Use para**: tabelas transacionais grandes, vendas, pedidos.

**Threads**: aumentar `+threads` para tabelas maiores. Padrão: 4. Máximo recomendado: 10.

### Incluir o Dia Atual

Por padrão, `nDaysAgo` sincroniza até o dia anterior. Use `+currentDay True` para incluir hoje:

```bash
python run.py --params +process nDaysAgo +table pedidos_vendas +days 11 +currentDay True
```

**Use para**: tabelas que precisam estar sempre frescas, até a última hora.

### Sincronização Incremental — Últimos N Meses

Sincroniza dados do último mês inteiro:

```bash
python run.py --params +process nMonthsAgo +table recebimentos_volumes +months 4
```

**Use para**: dados de longo prazo que mudam raramente, faturamento histórico.

### Sincronização por Unidade

Alguns dados precisam de controle por unidade (ex: estoque por CD):

```bash
python run.py --params +process perUnit +table estoque +unit 2
```

Rodar para cada unidade (2, 3, 4, ..., 19).

### Combinações Comuns

```bash
# Atualizações rápidas em horários de pico
python run.py --params +process nDaysAgo +table venda +days 1 +threads 5

# Sincronização completa noturna
python run.py --params +table cliente +truncate True
python run.py --params +table produto +truncate True

# Dados incrementais mensais
python run.py --params +process nMonthsAgo +table vendas_imagem +months 6

# Múltiplas tabelas em sequência
python run.py --params +table cliente +truncate True && \
python run.py --params +process nDaysAgo +table venda +days 10 +threads 10 && \
python run.py --params +table produto +truncate True
```

## Monitoramento

### Logs em Tempo Real

```bash
# Ver logs da execução atual
tail -f logs/2026/04/20260428.log

# Filtrar por tabela específica
grep "cliente" logs/2026/04/20260428.log

# Filtrar apenas erros
grep "ERROR" logs/2026/04/20260428.log
```

### Verificar Erros do Dia

```bash
# Todos os erros
python scripts/check_errors.py

# Erros em um intervalo horário
python scripts/check_errors.py --since 10:00 --until 16:00

# Erros de outro dia
python scripts/check_errors.py --date 2026-04-27
```

### Testar Notificações Telegram

```bash
python scripts/check_telegram.py
```

Deve enviar uma mensagem de teste para seu chat.

## Performance

### Dicas de Otimização

1. **Aumentar `+threads`** para tabelas com muitos registros
   ```bash
   python run.py --params +process nDaysAgo +table venda +days 5 +threads 20
   ```

2. **Usar `nDaysAgo` em vez de completa** para tabelas transacionais
   ```bash
   # Lento (copia tudo)
   python run.py --params +table venda +truncate True
   
   # Rápido (só últimos 10 dias)
   python run.py --params +process nDaysAgo +table venda +days 10 +threads 10
   ```

3. **Rodar tabelas pequenas juntas** para aproveitar conexão aberta
   ```bash
   python run.py --params +table cliente +truncate True
   python run.py --params +table produto +truncate True
   ```

### Estimativa de Tempo

Processamento típico: **1 milhão de registros / 30 segundos** (varia com tamanho de cada linha).

Para estimar:
```
rows / 1,000,000 * 30 segundos = tempo_estimado
```

Exemplo: 500k linhas = ~15 segundos.

## Agendamentos

Veja [Deployment](deployment.md) para aprender a configurar cron jobs.
