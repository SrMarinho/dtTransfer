from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class GruposEmpresa(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'grupos_empresa'
        self.columns = ['grupo_empresa_id', 'nome']
