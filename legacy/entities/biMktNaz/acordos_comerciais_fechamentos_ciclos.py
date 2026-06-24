from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComerciaisFechamentosCiclos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_fechamentos_ciclos'
        self.columns = [
            "acordo_comercial_ciclo",
            "acordo_comercial",
            "ciclo",
            "data_fechamento_inicial",
            "data_fechamento_final",
            "formulario_origem_fechamento",
            "tab_master_origem_fechamento",
            "reg_master_origem_fechamento",
            "meta_apuracao",
        ]
