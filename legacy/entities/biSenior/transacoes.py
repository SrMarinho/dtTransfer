from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Transacoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'transacoes'
        self.columns = ['empresa_id', 'codigo_transacao', 'modulo', 'descricao_transacao', 'cfop_codigo', 'tipo_operacao']
