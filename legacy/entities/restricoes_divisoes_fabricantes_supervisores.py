from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesSupervisores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_supervisores'
        self.columns = [
            'restricao_divisao_fabricante_supervisor', 
            'restricao_divisao_fabricante', 
            'supervisor', 
            'tipo_restricao', 
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_supervisores.sql', 'r') as file:
            return file.read()
