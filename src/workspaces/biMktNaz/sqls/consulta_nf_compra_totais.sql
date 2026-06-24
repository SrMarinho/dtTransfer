SELECT
    src.NF_COMPRA_TOTAL AS nf_compra_total,
    src.NF_COMPRA       AS nf_compra,
    src.TOTAL_PRODUTOS  AS total_produtos,
    src.TOTAL_GERAL     AS total_geral,
    src.TOTAL_DESCONTOS AS total_descontos,
    src.TOTAL_NF        AS total_nf
FROM NF_COMPRA_TOTAIS src WITH(NOLOCK)
