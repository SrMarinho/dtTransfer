from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class Transacao(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'transacao'
        self.columns = ['cod_empresa', 'cod_transacao', 'modulo_sistema', 'descricao_transacao', 'cfop', 'aplicacao_operacao']
