from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComerciaisSelloutsProducaoFabricas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_sellouts_produtos_fabricas'
        self.columns = [
            "acordo_comercial_sellout_produto_fabrica",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "acordo_comercial",
            "empresa",
            "produto",
            "valor_unitario",
        ]
