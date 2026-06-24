from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class TempGrupoProd(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'temp_grupo_prod'
        self.columns = [
            'produto', 
            'grupo', 
            'subgrupo'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_temp_grupo_prod.sql', 'r') as file:
            return file.read()