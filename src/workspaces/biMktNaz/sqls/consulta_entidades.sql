SELECT
    src.ENTIDADE          AS entidade,
    src.NOME              AS nome,
    src.NOME_FANTASIA     AS nome_fantasia,
    src.INSCRICAO_FEDERAL AS inscricao_federal,
    src.TIPO              AS tipo,
    src.ATIVO             AS ativo
FROM ENTIDADES src WITH(NOLOCK)
