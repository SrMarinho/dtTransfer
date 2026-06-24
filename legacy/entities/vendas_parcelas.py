from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class VendasParcelas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'vendas_parcelas'
        self.columns = [
            'venda_parcela', 
            'registro_procfit', 
            'dias', 
            'vencimento', 
            'percentual', 
            'valor', 
            'titulo'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_vendas_parcelas.sql', 'r') as file:
            return file.read()
