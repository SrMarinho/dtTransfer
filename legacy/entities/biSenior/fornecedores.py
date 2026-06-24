from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Fornecedores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'fornecedores'
        self.columns = ['fornecedor_id', 'nome_fantasia', 'grupo_empresa_id']
