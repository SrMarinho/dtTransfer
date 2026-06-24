from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class BaseSegregado(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'base_segregado'
        self.columns = [
            'produto', 
            'produto_descricao', 
            'marca', 
            'marca_descricao', 
            'centro_estoque', 
            'centro_estoque_descricao', 
            'empresa', 
            'lote', 
            'validade', 
            'estoque_saldo', 
            'codigo_localizador', 
            'codigo_localizador_descricao', 
            'curva', 
            'situacao_produto', 
            'comprador', 
            'custo_gerencial', 
            'custo_contabil'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_base_segregado.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def deleteDay(self, startDate, endDate):
        ...
