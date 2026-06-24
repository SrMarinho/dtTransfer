from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class ModalidadesAcordosComerciais(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'modalidades_acordos_comerciais'
        self.columns = [
            "modalidade_acordo_comercial",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "descricao",
        ]
