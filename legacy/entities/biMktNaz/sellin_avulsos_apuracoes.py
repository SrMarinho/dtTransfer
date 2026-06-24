from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class SellinAvulsosApuracoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'sellin_avulsos_apuracoes'
        self.columns = [
            "sellin_avulso_apuracao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "data_hora",
            "usuario_logado",
            "empresa",
            "movimento",
            "movimento_ini",
            "movimento_fim",
            "entidade_filtro",
            "gerar_parcelas",
            "processar",
            "finalizar",
            "cancelada",
            "status_controladoria",
            "observacao_aprovacao",
            "registro_aprovacao",
            "data_hora_aprovacao",
        ]
