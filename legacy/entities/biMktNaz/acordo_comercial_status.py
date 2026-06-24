from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordoComercialStatus(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordo_comercial_status'
        self.columns = [
            "status_acordo_comercial",
            "descricao",
        ]
