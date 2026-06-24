from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Fornecedor(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'fornecedor'
        self.columns = ['cod_fornecedor', 'nome_fantasia_fornecedor', 'cod_grupo_empresa']
