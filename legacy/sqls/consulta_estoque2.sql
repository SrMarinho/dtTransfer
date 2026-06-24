select
    empresa,
    produto,
    estoque_saldo,
    preco_venda,
    data,
    created_at,
    pedidos_saldo,
    saldo_total,
    situacao_produto,
    legenda,
    situacao_compra
FROM
    estoque
where
    data = 'REPLACE_START_DATE'