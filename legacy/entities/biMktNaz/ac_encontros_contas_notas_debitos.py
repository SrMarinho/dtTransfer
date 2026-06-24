from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcEncontrosContasNotasDebitos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_encontros_contas_notas_debitos'
        self.columns = [
            "ac_encontro_conta_nota_debito",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "ac_encontro_conta",
            "ac_provisao_receber",
            "ac_provisao_receber_valor",
            "ac_recebimento",
            "ac_recebimento_valor",
            "data_aplicacao",
            "valor_aplicado",
        ]
