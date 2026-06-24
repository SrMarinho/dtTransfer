SELECT
    src.OPERACAO_FISCAL AS operacao_fiscal,
    src.DESCRICAO       AS descricao,
    src.TIPO_OPERACAO   AS tipo_operacao,
    src.CFOP_INTERNA    AS cfop_interna,
    src.RECEBIMENTO     AS recebimento
FROM OPERACOES_FISCAIS src WITH(NOLOCK)
