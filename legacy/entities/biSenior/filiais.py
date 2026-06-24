from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Filiais(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'filiais'
        self.columns = ['empresa_id', 'filial_id', 'sigla_filial', 'nome_filial']
