from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Estoque(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'estoque'
        self.columns = [
            'empresa', 
            'produto', 
            'estoque_saldo', 
            'pedidos_saldo', 
            'saldo_total', 
            'preco_venda', 
            'data', 
            'situacao_produto', 
            'legenda', 
            'situacao_compra'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_estoque.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e