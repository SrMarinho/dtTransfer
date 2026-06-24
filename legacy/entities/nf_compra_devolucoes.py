from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class NfCompraDevolucoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'nf_compra_devolucoes'
        self.columns = [
            'nf_compra_devolucao', 
            'data_hora', 
            'nf_compra', 
            'empresa', 
            'nf_numero', 
            'emissao', 
            'movimento', 
            'saida'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_nf_compra_devolucoes.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
