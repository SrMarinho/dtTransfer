from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesDivisoesFabricantesClientes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_divisoes_fabricantes_clientes'
        self.columns = [
            'restricao_divisao_fabricante_cliente', 
            'restricao_divisao_fabricante', 
            'codigo_cliente', 
            'codigo_grupo', 'descricao', 
            'tipo_restricao', 
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_divisoes_fabricantes_clientes.sql', 'r') as file:
            return file.read()
