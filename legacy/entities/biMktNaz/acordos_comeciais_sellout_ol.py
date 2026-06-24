from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComeciaisSelloutOl(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comeciais_sellout_ol'
        self.columns = [
            "acordo_comercial_sellout_ol",
            "acordo_comercial",
            "configuracao_ol",
            "validade_inicial",
            "validade_final",
            "desconto",
        ]
