from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class PedidosComprasEncerramento(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pedidos_compras_encerramento'
        self.columns = [
           'id', 
           'unidade', 
           'pedido_compra', 
           'data_encerramento', 
           'entidade'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_pedidos_compras_encerramento.sql', 'r') as file:
            return file.read()
