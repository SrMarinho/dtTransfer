from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class PedidosComprasEncerramentoProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pedidos_compras_encerramento_produtos'
        self.columns = [
            'id', 
            'pedido_compra_encerramento', 
            'pedido_compra', 
            'produto', 
            'quantidade'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_pedidos_compras_encerramento_produtos.sql', 'r') as file:
            return file.read()

    def createTable(self):
        creationQuery = """
        """
