from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class NfCompra(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'nf_compra'
        self.columns = [
            'unidade', 
            'nf_compra', 
            'nf_numero', 
            'pedido_compra', 
            'entidade', 
            'data_emissao', 
            'data_entrada', 
            'chave_nfe', 
            'dias'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_nf_compra.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e