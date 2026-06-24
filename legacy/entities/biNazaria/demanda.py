from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Demanda(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BINAZARIA
        self.name = 'demanda'
        self.columns = [
            "cd",
            "produto",
            "demanda_dia_ponderada_original",
            "demanda_dia_ponderada",
            "mes",
            "ano",
            "data",
        ]
    
    def getQuery(self) -> str:
        with open('sqls/biNazaria/consulta_demanda.sql', 'r') as file:
            return file.read()
