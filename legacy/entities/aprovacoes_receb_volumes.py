from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class AprovacoesRecebVolumes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'aprovacoes_receb_volumes'
        self.columns = [
            'empresa', 
            'data_hora', 
            'recebimento', 
            'entidade'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_aprovacoes_receb_volumes.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
