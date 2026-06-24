from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComerciaisMarcas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_marcas'
        self.columns = [
            "acordo_comercial_marca",
            "acordo_comercial",
            "marca",
            "desconto_padrao",
            "porcentagem_verba",
            "desconto_adicional",
        ]