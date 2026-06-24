from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class GruposEconomicosEntidadesMarcas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_economicos_entidades_marcas'
        self.columns = [
            "marca",
            "grupo_economico",
            "entidade",
            "descricao",
            "estado",
        ]
