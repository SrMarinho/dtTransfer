from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoesParcelas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes_parcelas'
        self.columns = [
            "sellout_apuracao_parcela",
            "sellout_apuracao",
            "entidade",
            "valor",
            "vencimento",
            "modalidade",
            "classif_financeira",
            "objeto_controle",
            "nf_numero",
            "acordo_comercial_sellout",
            "ac_sellout",
            "empresa",
            "total_credito",
            "total_debito",
            "centro_custo",
        ]
