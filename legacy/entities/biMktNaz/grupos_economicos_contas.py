from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class GruposEconomicosContas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_economicos_contas'
        self.columns = [
            "grupo_economico_conta",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "grupo_economico",
            "nome",
            "descricao",
            "analista_responsavel",
            "comprador",
            "limite_maximo_debito",
        ]
