from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class EstoqueMinimo(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BINAZARIA
        self.name = 'estoque_minimo'
        self.columns = [
            "id_empresa",
            "id_produto",
            "dt_referencia",
            "estoque_minimo",
            "estoque_minimo_dia",
            "validade_min"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/biNazaria/consulta_estoque_minimo.sql', 'r') as file:
            return file.read()
