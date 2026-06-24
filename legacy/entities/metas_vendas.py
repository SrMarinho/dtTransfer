from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 
from legacy.config.databases.biMktNaz import BiMktNaz

class MetasVendas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'metas_vendas'
        self.columns = [
            'meta_venda',
            'data_hora',
            'ano',
            'mes',
            'descricao',
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_metas_vendas.sql', 'r') as file:
            return file.read()

    def createTable(self):
        creationQuery = """
            CREATE TABLE IF NOT EXISTS metas_vendas
            (
                meta_venda numeric(15,0),
                data_hora timestamp without time zone,
                ano numeric(4,0),
                mes numeric(2,0),
                descricao character varying(60),
                empresa numeric(15,0)
            );
        """
