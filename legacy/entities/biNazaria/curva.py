from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Curva(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BINAZARIA
        self.name = 'curva'
        self.columns = [
            "cd",
            "produto",
            "curva",
            "data_curva",
        ]
    
    def getQuery(self) -> str:
        with open('sqls/biNazaria/consulta_curva.sql', 'r') as file:
            return file.read()
