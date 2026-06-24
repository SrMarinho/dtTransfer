from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class TiposTitulo(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'tipos_titulo'
        self.columns = ['tipo_titulo_id', 'descricao']
