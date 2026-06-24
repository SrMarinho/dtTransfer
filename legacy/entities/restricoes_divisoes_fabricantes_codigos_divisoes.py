from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesCodigosDivisoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_codigos_divisoes'
        self.columns = [
            'restricao_divisao_fabricante_codigo_divisao', 
            'restricao_divisao_fabricante', 
            'codigo_divisao'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_codigos_divisoes.sql', 'r') as file:
            return file.read()
