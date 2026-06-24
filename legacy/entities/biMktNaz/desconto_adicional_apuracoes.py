from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class DescontoAdicionalApuracoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'desconto_adicional_apuracoes'
        self.columns = [
            "desconto_adicional_apuracao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "data_hora",
            "usuario_logado",
            "empresa",
            "entidade",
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
