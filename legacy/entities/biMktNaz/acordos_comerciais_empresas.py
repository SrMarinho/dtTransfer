from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComerciaisEmpresas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_empresas'
        self.columns = [
            "acordo_comercial_empresa",
            "acordo_comercial",
            "empresa",
        ]