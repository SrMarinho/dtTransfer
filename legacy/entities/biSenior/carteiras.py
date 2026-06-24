from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Carteiras(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'carteiras'
        self.columns = [
            'carteira',
            'descricao_carteira',
        ]
