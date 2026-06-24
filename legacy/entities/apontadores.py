from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Apontadores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'apontadores'
        self.columns = [
            'apontador', 
            'descricao', 
            'validade_inicial', 
            'validade_final', 
            'tipo_apontador', 
            'projeto', 
            'identificador', 
            'projeto_industria'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_apontadores.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
