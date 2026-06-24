from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class PedidosVendasProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pedidos_vendas_produtos'
        self.columns = [
            'pedido_venda_validacao',
            'pedido_venda',
            'produto',
            'descricao_produto',
            'motivo',
            'valor_unitario',
            'desconto',
            'total_desconto',
            'quantidade_atendida',
            'quantidade_digitada',
            'valor_atendido',
            'valor_digitado',
            'condicao_pagamento',
            'data_hora'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_pedidos_vendas_produtos.sql', 'r') as file:
            return file.read()
    
    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_hora::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
