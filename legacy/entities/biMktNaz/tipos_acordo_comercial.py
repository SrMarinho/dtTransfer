from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class TiposAcordoComercial(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'tipos_acordo_comercial'
        self.columns = [
            "tipo_acordo_comercial",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "descricao",
            "fechamento",
            "classif_financeira",
            "gerar_financeiro_pelo_acordo_comercial",
            "tipo_transacao",
            "conta_contabil_integracao",
            "centro_custo_integracao",
            "serie_integracao",
            "centro_custo",
            "objeto_controle",
            "sellin",
            "credito_apuracao",
            "obrigatorio_sugestao_compra",
        ]
