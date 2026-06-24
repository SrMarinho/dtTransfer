SELECT
    src.COMPRADOR AS comprador,
    src.NOME      AS nome
FROM COMPRADORES src WITH(NOLOCK)
