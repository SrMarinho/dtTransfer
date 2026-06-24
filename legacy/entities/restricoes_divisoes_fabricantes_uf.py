from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesUf(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_uf'
        self.columns = [
            'id',
            'restricao_divisao_fabricante_uf', 
            'restricao_divisao_fabricante', 
            'estado', 
            'tipo_restricao', 
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_uf.sql', 'r') as file:
            return file.read()
