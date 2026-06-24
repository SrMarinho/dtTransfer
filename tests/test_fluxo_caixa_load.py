#!/usr/bin/env python
import sys
from factories.queryable_factory import QueryableFactory
from processes.regular_query import RegularQuery

tables = [
    'biSenior/titulos_receber',
    'biSenior/transacoes',
    'biSenior/notas_fiscais_saida',
    'biSenior/clientes',
    'biSenior/tipos_titulo',
    'biSenior/filiais',
    'biSenior/portadores',
    'biSenior/carteiras_cobranca',
    'biSenior/grupos_empresa',
    'biSenior/titulos_pagar',
    'biSenior/notas_fiscais_entrada',
    'biSenior/fornecedores',
]

print("="*80)
print("Testing load for all 12 Fluxo de Caixa tables")
print("="*80)

failed = []
success = []

for table_name in tables:
    print(f"\nLoading {table_name}...", end=" ")
    try:
        params = {'table': table_name, 'truncate': True}
        process = RegularQuery(params)
        process.run()

        table = QueryableFactory.getInstance(table_name, {})
        to_conn = table.toDriver.connection()
        cursor = to_conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table.name}")
        count = cursor.fetchone()[0]
        cursor.close()
        to_conn.close()

        print(f"OK [{count} rows]")
        success.append((table_name, count))
    except Exception as e:
        print(f"FAILED")
        print(f"  Error: {str(e)[:100]}")
        failed.append((table_name, str(e)))

print("\n" + "="*80)
print(f"Results: {len(success)}/{len(tables)} successful")
print("="*80)

if success:
    print("\nSuccessful tables:")
    total_rows = 0
    for table, count in success:
        table_short = table.split('/')[-1]
        print(f"  [OK] {table_short:35} {count:>10,} rows")
        total_rows += count
    print(f"\n  Total rows loaded: {total_rows:,}")

if failed:
    print("\nFailed tables:")
    for table, error in failed:
        table_short = table.split('/')[-1]
        print(f"  [FAILED] {table_short}")
        print(f"    Error: {error[:150]}")
    sys.exit(1)
else:
    print("\n✓ All tables loaded successfully!")
    sys.exit(0)
