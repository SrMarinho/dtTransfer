from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesTotais(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_totais'
        self.columns = [
            "sellout_apuracao_totais",
            "sellout_apuracao",
            "total_valores",
            "total_parcelas",
            "total_valores_compras",
        ]
