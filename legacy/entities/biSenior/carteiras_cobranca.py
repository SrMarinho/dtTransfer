from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class CarteirasCobranca(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'carteiras_cobranca'
        self.columns = ['carteira_id', 'descricao']
