SELECT
    src.TIPO_OPERACAO AS tipo_operacao,
    src.DESCRICAO     AS descricao
FROM TIPOS_OPERACOES src WITH(NOLOCK)
