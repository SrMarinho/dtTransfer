from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SelloutApuracoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellout_apuracoes'
        self.columns = [
            "sellout_apuracao",
            "data_hora",
            "empresa",
            "entidade_filtro",
            "processar",
            "finalizar",
            "movimento",
            "movimento_ini",
            "movimento_fim",
            "gerar_parcelas",
            "data_limite_fechamento",
            "status_controladoria",
            "observacao_aprovacao",
            "registro_aprovacao",
            "data_hora_aprovacao",
        ]

