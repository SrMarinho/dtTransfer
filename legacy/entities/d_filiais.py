from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Dfiliais(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'd_filiais'
        self.columns = [
            'empresa',
            'filial',
            'nome_fantasia',
            'uf',
            'cidade',
            'cod_fil_sis_origem'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_d_filiais.sql', 'r') as file:
            return file.read()

    def createTable(self):
        creationQuery = """
            CREATE TABLE d_filiais (
                empresa INTEGER,
                filial INTEGER,
                nome_fantasia VARCHAR(30),
                uf VARCHAR(2),
                cidade VARCHAR(60),
                cod_fil_sis_origem VARCHAR(3)
            );
        """
