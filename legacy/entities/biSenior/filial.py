from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Filial(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'filial'
        self.columns = ['cod_empresa', 'cod_filial', 'filial_sistema_origem', 'nome_filial']
