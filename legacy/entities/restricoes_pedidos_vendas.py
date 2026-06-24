from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesPedidosVendas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_pedidos_vendas'
        self.columns = [
            'restricao_pedido_venda', 
            'data_hora', 
            'descricao', 
            'pedido_venda_parametro_entidade', 
            'observacao', 
            'movimento_inicial', 
            'movimento_final'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_pedidos_vendas.sql', 'r') as file:
            return file.read()
