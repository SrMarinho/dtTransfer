#!/usr/bin/env python
import sys
from datetime import datetime, timedelta
from factories.queryable_factory import QueryableFactory
from processes.regular_query import RegularQuery

tables = [
    'biSenior/titulo_receber',
    'biSenior/transacao',
    'biSenior/nota_fiscal_saida',
    'biSenior/cliente',
    'biSenior/tipo_titulo',
    'biSenior/filial',
    'biSenior/portador',
    'biSenior/carteira_cobranca',
    'biSenior/grupo_empresa',
    'biSenior/titulo_pagar',
    'biSenior/nota_fiscal_entrada',
    'biSenior/fornecedor',
]

print("="*80)
print("Testing load for all 12 tables")
print("="*80)

failed = []
success = []

for table_name in tables:
    print(f"\nLoading {table_name}...", end=" ")
    try:
        # Pass table name and params dict to RegularQuery
        params = {'table': table_name}
        process = RegularQuery(params)
        process.run()

        # Verify row count
        table = QueryableFactory.getInstance(table_name, {})
        to_conn = table.toDriver.connection()
        cursor = to_conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table.name}")
        count = cursor.fetchone()[0]
        cursor.close()
        to_conn.close()

        print(f"OK [loaded {count} rows]")
        success.append((table_name, count))
    except Exception as e:
        print(f"FAILED: {str(e)[:80]}")
        failed.append((table_name, str(e)))

print("\n" + "="*80)
print(f"Results: {len(success)}/{len(tables)} successful")
print("="*80)

if success:
    print("\nSuccessful tables:")
    for table, count in success:
        print(f"  [OK] {table}: {count} rows")

if failed:
    print("\nFailed tables:")
    for table, error in failed:
        print(f"  [FAILED] {table}")
        print(f"    Error: {error[:150]}")
    sys.exit(1)
else:
    print("\nAll tables loaded successfully!")
    sys.exit(0)
