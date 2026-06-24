from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AprovacoesApuracoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'aprovacoes_apuracoes'
        self.columns = [
            "aprovacao_apuracao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "aprovacao",
            "tab_origem_apuracao",
            "apuracao",
            "acordo_comercial",
            "valor_apurado_debito",
            "valor_apurado_credito",
            "status_controladoria",
            "observacao",
            "tipo_avulso",
        ]
