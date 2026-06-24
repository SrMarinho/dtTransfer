from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_produtos'
        self.columns = [
            "sellout_apuracao_produto",
            "sellout_apuracao",
            "empresa",
            "nf_numero",
            "pedido_venda",
            "configuracao_ol",
            "produto",
            "quantidade",
            "valor_unitario",
            "total_produto",
            "total_desconto",
            "percentual_reembolso",
            "valor_ressarcimento",
            "margem",
            "desconto_arquivo",
            "total_credito",
            "total_debito",
            "custo_operacional",
            "total_desconto_produto",
        ]

