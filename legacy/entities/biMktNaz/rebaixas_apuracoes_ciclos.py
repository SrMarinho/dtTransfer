from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class RebaixasApuracoesCiclos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'rebaixas_apuracoes_ciclos'
        self.columns = [
            "rebaixa_apuracao_ciclo",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "rebaixa_apuracao",
            "acordo_comercial",
            "acordo_comercial_pai",
            "ciclo",
            "data_fechamento_inicial",
            "data_fechamento_final",
        ]
