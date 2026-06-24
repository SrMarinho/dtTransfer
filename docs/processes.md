# Processos ETL

DataReplicator implementa 4 processos ETL com diferentes estratégias de sincronização.

## RegularQuery

**Sincronização completa.**

### Fluxo

```
1. Query origem (sem filtro de data)
2. Truncar tabela destino (opcional)
3. Carregar todos os registros
4. Commit
```

### Parâmetros

```bash
python run.py --params +table cliente +truncate True
```

- `+truncate True`: recomendado para referências
- `+truncate False` (padrão): append de novos dados

### Quando Usar

- ✅ Tabelas pequenas/referências: `cliente`, `produto`, `configuracoes_ol`, `laboratorios`
- ✅ Primeira sincronização de uma tabela
- ❌ Dados transacionais grandes (slow)

### Performance

- Tempo: proporcional ao tamanho total da tabela
- Memória: processa em chunks de 50k linhas

### SQL Gerado

```sql
SELECT * FROM cliente
-- sem filtro de data
```

---

## nDaysAgo

**Sincronização incremental por dias com multithreading.**

### Fluxo

```
1. Calcular data range (hoje - N dias até hoje)
2. Dividir range em N threads
3. Cada thread executa em paralelo:
   - Query com filtro REPLACE_START_DATE / REPLACE_END_DATE
   - INSERT dos resultados
4. Commit
```

### Parâmetros

```bash
python run.py --params +process nDaysAgo \
  +table venda \
  +days 10 \
  +threads 10 \
  +currentDay True
```

- `+days`: quantos dias atrás sincronizar
- `+threads`: threads paralelas (padrão: 4, máx: ~20)
- `+currentDay True`: incluir hoje (padrão: False, para evitar dados incompletos)

### Quando Usar

- ✅ Dados transacionais: `venda`, `pedidos_vendas`, `notas_canceladas`
- ✅ Tabelas que mudam frequentemente
- ✅ Altíssimo volume (1M+ linhas)
- ❌ Tabelas sem coluna de data

### Performance

- Multithreading reduz tempo em ~O(days / threads)
- 10 dias com 10 threads ≈ 1 dia de processamento sequencial

### SQL Gerado

```sql
SELECT * FROM venda
WHERE data_venda >= '2026-04-18'  -- REPLACE_START_DATE
  AND data_venda <  '2026-04-19'  -- REPLACE_END_DATE
```

Template placeholders:
- `REPLACE_START_DATE`: primeiro dia do range
- `REPLACE_END_DATE`: dia seguinte (exclusivo)

---

## nMonthsAgo

**Sincronização incremental por meses.**

### Fluxo

```
1. Calcular mês range (hoje - N meses até hoje)
2. Para cada mês, execute sequencialmente:
   - Query com REPLACE_START_DATE / REPLACE_END_DATE (1º até último dia do mês)
   - INSERT dos resultados
3. Commit
```

### Parâmetros

```bash
python run.py --params +process nMonthsAgo \
  +table vendas_imagem \
  +months 6
```

- `+months`: quantos meses atrás sincronizar

### Quando Usar

- ✅ Dados históricos que mudam raramente
- ✅ Tabelas com muitos meses de dados
- ✅ Melhor que `nDaysAgo` para dados antigos
- ❌ Dados que mudam dentro do mesmo mês

### Performance

- Sequencial (sem threading)
- 6 meses = 6 queries sequenciais
- Mais lento que `nDaysAgo` mas econômico para histórico

### SQL Gerado

```sql
SELECT * FROM vendas_imagem
WHERE data_venda >= '2025-10-01'  -- REPLACE_START_DATE (1º do mês)
  AND data_venda <  '2025-11-01'  -- REPLACE_END_DATE (1º do próximo)
```

---

## PerUnit

**Sincronização por unidade/item individual.**

### Fluxo

```
1. Para unidade específica (unit=X):
   - Query com WHERE unit_id = X
   - INSERT dos resultados
2. Commit
```

### Parâmetros

```bash
python run.py --params +process perUnit \
  +table estoque \
  +unit 2
```

- `+unit`: ID da unidade (número)

### Quando Usar

- ✅ Dados por CD/unidade: `estoque` (19 CDs)
- ✅ Quando sincronização global é lenta
- ✅ Distribuir load ao longo do dia

### Performance

- 1 query por unidade
- Ideal para paralelizar em script externo (ex: loop de 2 a 19)

### SQL Gerado

```sql
SELECT * FROM estoque
WHERE unit_id = 2
```

### Exemplo: Sincronizar Todas as Unidades

```bash
for unit in {2..19}; do
  python run.py --params +process perUnit +table estoque +unit $unit
done
```

---

## Comparação Rápida

| Processo | Uso | Velocidade | Threading | Filtro de Data |
|----------|-----|-----------|-----------|---|
| **RegularQuery** | Referências pequenas | Rápido | Não | Não |
| **nDaysAgo** | Dados transacionais | Muito rápido | ✓ Sim | ✓ Sim |
| **nMonthsAgo** | Histórico de meses | Rápido | Não | ✓ Sim |
| **PerUnit** | Dados por unidade | Varia | Não | Opcional |

---

## Adicionando Novos Processos

Novos processos herdam de `processes.process.Process`:

```python
class MyProcess(Process):
    def __init__(self, params):
        self.params = params
    
    def run(self):
        table = QueryableFactory.getInstance(self.params['table'], self.params)
        # ... sua lógica
        table.insert(rows)
        return {'rows_inserted': len(rows), 'duration_seconds': elapsed}
```

Registre em `factories/process_factory.py`:

```python
'myprocess': MyProcess(params)
```

Agora use:

```bash
python run.py --params +process myprocess +table cliente
```
