from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class GruposEconomicos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_economicos'
        self.columns = [
            "grupo_economico",
            "nome",
        ]