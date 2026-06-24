from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class ModalidadesCreditos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'modalidades_creditos'
        self.columns = [
            "modalidade_credito",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "nome_modalidade",
        ]
