DECLARE @EMPRESA NUMERIC(15) = "UNIDADE_ALTERA"

SELECT @EMPRESA                                                                 AS empresa,
       A.PRODUTO                                                                AS produto,
	   A.GRUPO_PRODUTO															AS grupo_produto,
       ISNULL((SELECT Y.PRECO_VENDA
                FROM PRODUTOS_VENDAS        Y WITH(NOLOCK)
                JOIN GRUPOS_PRECOS_EMPRESAS Z WITH(NOLOCK) ON Z.GRUPO_PRECO = Y.GRUPO_PRECO
                                                          AND Z.EMPRESA_USUARIA = @EMPRESA
                        WHERE Y.PRODUTO = A.PRODUTO), 0)                        AS preco_venda
    FROM      PRODUTOS               A WITH(NOLOCK)
    LEFT JOIN ESTOQUE_ATUAL          D WITH(NOLOCK) ON D.PRODUTO         = A.PRODUTO
                                                    AND D.CENTRO_ESTOQUE  = IIF(@EMPRESA = 11, 100, (@EMPRESA * 100))
    LEFT JOIN (
            SELECT PRODUTO,
                   SUM(SALDO) SALDO
                FROM PEDIDOS_COMPRAS_PRODUTOS_SALDO A WITH(NOLOCK)
                JOIN PEDIDOS_COMPRAS                B WITH(NOLOCK) ON A.PEDIDO_COMPRA = B.PEDIDO_COMPRA
                    WHERE B.EMPRESA = @EMPRESA
                GROUP BY PRODUTO
                    HAVING SUM(SALDO) > 0
            ) AS C ON C.PRODUTO = A.PRODUTO
    GROUP BY A.PRODUTO, A.GRUPO_PRODUTO