from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class TituloReceber(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'titulo_receber'
        self.columns = ['cod_empresa', 'cod_filial', 'cod_tipo_titulo', 'num_titulo', 'cod_transacao', 'cod_serie_nota', 'num_nota_fiscal', 'data_emissao', 'vencimento_original', 'data_provavel_pagamento', 'ultimo_pagamento', 'cod_portador', 'cod_carteira', 'cod_cliente', 'cod_representante', 'num_contrato', 'situacao_titulo', 'valor_original', 'valor_aberto', 'perc_multa', 'perc_juros', 'tipo_juros', 'valor_desconto']
