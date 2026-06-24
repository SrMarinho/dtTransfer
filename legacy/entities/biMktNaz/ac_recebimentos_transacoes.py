from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcRecebimentosTransacoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_recebimentos_transacoes'
        self.columns = [
            "ac_recebimento_transacao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "registro_controle",
            "registro_controle_ii",
            "ac_recebimento",
            "data",
            "debito",
            "credito",
        ]
