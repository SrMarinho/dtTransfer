from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcordosComerciaisSelloutsDescProdutosExcecoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'acordos_comerciais_sellouts_desc_produtos_excecoes'
        self.columns = [
            "acordo_comercial_sellout_desconto_produto_excecao",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "acordo_comercial",
            "produto",
            "desconto",
            "margem",
            "icms_origem",
        ]
