from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes'
        self.columns = [
           'restricao_divisao_fabricante', 
           'codigo_divisao', 
           'data_hora', 
           'descricao', 
           'observacao', 
           'movimento_inicial', 
           'movimento_final'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes.sql', 'r') as file:
            return file.read()
