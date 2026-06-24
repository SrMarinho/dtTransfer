from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesPedidosVendasUf(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_pedidos_vendas_uf'
        self.columns = [
            'restricao_pedido_venda_uf', 
            'restricao_pedido_venda', 
            'uf', 
            'tipo_restricao', 
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_pedidos_vendas_uf.sql', 'r') as file:
            return file.read()
