from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class GruposPrecosEmpresas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_precos_empresas'
        self.columns = [
            "grupo_preco_empresa",
            "grupo_preco",
            "empresa_usuaria"
        ]
