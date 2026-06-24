from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 
from legacy.config.databases.biMktNaz import BiMktNaz

class Identificadores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'identificadores'
        self.columns = [
            "identificador",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "descricao"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_identificadores.sql', 'r') as file:
            return file.read()

    def deleteDay(self, startDate, endDate):
        ...

    def createTable(self):
        creationQuery = """
            CREATE TABLE IF NOT EXISTS identificadores
            (
                identificador numeric(15,0),
                formulario_origem numeric(6,0),
                tab_master_origem numeric(6,0),
                reg_master_origem numeric(15,0),
                reg_log_inclusao numeric(15,0),
                descricao character varying(60)
            );
        """
