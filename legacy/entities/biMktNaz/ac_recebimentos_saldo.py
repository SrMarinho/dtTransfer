from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcRecebimentosSaldo(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_recebimentos_saldo'
        self.columns = [
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "ac_recebimento",
            "objeto_controle",
            "saldo",
            "situacao",
        ]
