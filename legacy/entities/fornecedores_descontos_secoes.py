from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class FornecedoresDescontosSecoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'fornecedores_descontos_secoes'
        self.columns = [
            "fornecedor_desconto_secao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "fornecedor_desconto",
            "secao_produto",
            "tipo"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_fornecedores_descontos_secoes.sql', 'r') as file:
            return file.read()