from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class VendasBoletos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'vendas_boletos'
        self.columns = [
            'venda_boleto', 
            'registro_procfit', 
            'dias', 
            'vencimento', 
            'percentual', 
            'valor', 
            'titulo'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_vendas_boletos.sql', 'r') as file:
            return file.read()
