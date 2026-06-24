SELECT
    src.NF_COMPRA_PARCELA AS nf_compra_parcela,
    src.NF_COMPRA         AS nf_compra,
    src.DIAS              AS dias,
    src.VENCIMENTO        AS vencimento,
    src.PERCENTUAL        AS percentual,
    src.VALOR             AS valor,
    src.TITULO            AS titulo,
    src.ENTIDADE          AS entidade
FROM NF_COMPRA_PARCELAS src WITH(NOLOCK)
