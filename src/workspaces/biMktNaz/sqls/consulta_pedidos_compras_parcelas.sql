SELECT
    src.PEDIDO_COMPRA_PARCELA AS pedido_compra_parcela,
    src.PEDIDO_COMPRA         AS pedido_compra,
    src.DIAS                  AS dias,
    src.VENCIMENTO            AS vencimento,
    src.PERCENTUAL            AS percentual,
    src.VALOR                 AS valor,
    src.PARCELA               AS parcela
FROM PEDIDOS_COMPRAS_PARCELAS src WITH(NOLOCK)
