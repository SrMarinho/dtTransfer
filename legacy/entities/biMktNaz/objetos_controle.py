from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class ObjetosControle(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'objetos_controle'
        self.columns = [
            "objeto_controle",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "descricao",
            "tipo_chave",
            "chave",
            "antecessor",
            "tipo_objeto",
            "conta",
            "guid",
            "ativo",
        ]
