from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class ProdutoCurva(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'produto_curva'
        self.columns = [
            'produto', 
            'empresa', 
            'curva'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_produto_curva.sql', 'r') as file:
            return file.read()