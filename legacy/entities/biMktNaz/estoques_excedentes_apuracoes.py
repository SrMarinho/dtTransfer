from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class EstoquesExcedentesApuracoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'estoques_excedentes_apuracoes'
        self.columns = [
            "estoque_excedente_apuracao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "data_hora",
            "usuario_logado",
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
