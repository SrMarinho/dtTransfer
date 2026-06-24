from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class NotaFiscalEntrada(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'nota_fiscal_entrada'
        self.columns = ['cod_empresa', 'cod_filial', 'cod_fornecedor', 'num_nota_fiscal', 'cod_serie_nota', 'transacao_produto', 'transacao_servico']
