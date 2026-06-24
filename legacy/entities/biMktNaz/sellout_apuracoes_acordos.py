from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesAcordos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_acordos'
        self.columns = [
            "sellout_apuracao_acordo",
            "sellout_apuracao",
            "ac_sellout",
            "grupo_economico_conta",
            "premiacao",
            "modalidade_acordo_comercial",
        ]
