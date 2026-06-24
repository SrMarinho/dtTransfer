from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class TituloPagar(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'titulo_pagar'
        self.columns = ['cod_empresa', 'cod_filial', 'cod_fornecedor', 'cod_transacao', 'cod_tipo_titulo', 'num_nota_fiscal', 'num_titulo', 'data_emissao', 'vencimento_original', 'data_provavel_pagamento', 'ultimo_pagamento', 'cod_portador', 'cod_carteira', 'num_contrato', 'situacao_titulo', 'valor_original', 'valor_aberto', 'perc_multa', 'perc_juros', 'tipo_juros', 'valor_desconto']
