from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComeciaisSelloutOlProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_sellouts_ol_produtos'
        self.columns = [
            "acordo_comercial_sellout_ol_produto",
            "acordo_comercial",
            "configuracao_ol",
            "produto",
            "desconto_industria",
            "porcentagem_verba",
        ]

