from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcEncontrosContas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_encontros_contas'
        self.columns = [
            "ac_encontro_conta",
            "data_hora",
            "empresa",
            "movimento",
            "bonificacao",
            "processar",
            "objeto_controle",
            "ac_encontro_conta_cancelamento",
        ]