from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesEmpresas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_empresas'
        self.columns = [
            'restricao_divisao_fabricante_empresa', 
            'restricao_divisao_fabricante', 
            'empresa', 
            'tipo_restricao'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_empresas.sql', 'r') as file:
            return file.read()
