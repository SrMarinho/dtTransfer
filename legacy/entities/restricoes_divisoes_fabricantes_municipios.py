from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesMunicipios(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_municipios'
        self.columns = [
            'restricao_divisao_fabricante_municipio', 
            'restricao_divisao_fabricante', 
            'municipio', 
            'tipo_restricao'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_municipios.sql', 'r') as file:
            return file.read()
