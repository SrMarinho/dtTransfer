from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Cliente(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'cliente'
        self.columns = ['cod_cliente', 'nome_fantasia_cliente', 'cod_grupo_empresa']
