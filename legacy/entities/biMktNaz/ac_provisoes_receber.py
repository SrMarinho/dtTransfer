from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcProvisoesReceber(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_provisoes_receber'
        self.columns = [
            "ac_provisao_receber",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "registro_controle",
            "registro_controle_ii",
            "empresa",
            "entidade",
            "valor",
            "numero_documento",
            "emissao",
            "movimento",
            "vencimento",
            "modalidade",
            "classif_financeira",
            "objeto_controle",
            "log_data_hora",
            "log_host_name",
            "log_app_name",
            "log_user_name",
            "acordo_comercial",
            "empresa_organizacao_oracle",
            "modalidade_gera_financeiro",
            "grupo_economico_conta",
        ]
