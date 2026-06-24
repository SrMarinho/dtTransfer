from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 
from legacy.config.databases.biMktNaz import BiMktNaz

class VendedoresProcfit(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'vendedores_procfit'
        self.columns = [
            'codigo_vendedor', 
            'nome_vendedor',
            'tipo_vendedor',
            'codigo_supervisor',
            'cargo_comercial', 
            'cargo_comercial_descricao',
            'comissao_liquidez',
            'comissao_venda'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_vendedores_procfit.sql', 'r') as file:
            return file.read()