SELECT
    src.REGISTRO      AS registro,
    src.NF_COMPRA     AS nf_compra,
    src.DATA_HORA     AS data_hora,
    src.PEDIDO_COMPRA AS pedido_compra,
    src.BLOQUEAR      AS bloquear,
    src.APROVACAO     AS aprovacao,
    src.TIPO          AS tipo,
    src.MOTIVO        AS motivo
FROM NF_COMPRA_DIVERGENCIAS_ENTRADA src WITH(NOLOCK)
