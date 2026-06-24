from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class ApontadoresProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'apontadores_produtos'
        self.columns = [
            'apontador', 
            'produto', 
            'desconto_total', 
            'desconto_distribuidora', 
            'desconto_industria'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_apontadores_produtos.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e