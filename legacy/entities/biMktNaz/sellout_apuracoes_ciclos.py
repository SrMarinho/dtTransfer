from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesCiclos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_ciclos'
        self.columns = [
            "sellout_apuracao_ciclo",
            "sellout_apuracao",
            "acordo_comercial",
            "acordo_comercial_pai",
            "ciclo",
            "data_fechamento_inicial",
            "data_fechamento_final",
        ]
