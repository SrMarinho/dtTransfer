from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class SupervisoresVendasProcfit(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'supervisores_vendas_procfit'
        self.columns = [
            'codigo_supervisor', 
            'nome_supervisor', 
            'codigo_gerente'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_supervisores_vendas_procfit.sql', 'r') as file:
            return file.read()
