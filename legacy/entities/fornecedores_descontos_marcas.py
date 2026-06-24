from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class FornecedoresDescontosMarcas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'fornecedores_descontos_marcas'
        self.columns = [
            "fornecedor_desconto_marca",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "fornecedor_desconto",
            "marca",
            "percentual_desconto",
            "tipo"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_fornecedores_descontos_marcas.sql', 'r') as file:
            return file.read()