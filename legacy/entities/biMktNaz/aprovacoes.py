from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class Aprovacoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'aprovacoes'
        self.columns = [
            "aprovacao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "data_hora",
            "usuario_logado",
            "descricao",
            "processar",
        ]
