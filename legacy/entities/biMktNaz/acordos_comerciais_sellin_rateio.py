from legacy.entities.queryable import Queryable
from factories.database_factory import Database


class AcordosComerciaisSellinRateio(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = "acordos_comerciais_sellin_rateio"
        self.columns = [
            "sellin_rateio",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "acordo_comercial",
            "conta_contabil",
            "percentual",
            "principal",
            "objeto_controle",
            "prioridade_desconto_adicional",
        ]
