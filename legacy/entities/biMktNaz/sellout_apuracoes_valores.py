from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesValores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_valores'
        self.columns = [
            "sellout_apuracao_valor",
            "sellout_apuracao",
            "entidade",
            "empresa",
            "total_produto",
            "total_desconto",
            "total_ressarcimento",
            "total_credito",
            "total_debito",
            "valor_operacional_interno",
            "valor_operacional_industria",
        ]
