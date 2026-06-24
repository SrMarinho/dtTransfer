from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class NotaFiscalSaida(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'nota_fiscal_saida'
        self.columns = ['cod_empresa', 'cod_filial', 'cod_serie_nota', 'num_nota_fiscal', 'transacao_produto', 'transacao_servico']
