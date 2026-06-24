from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 
from legacy.config.databases.biMktNaz import BiMktNaz

class GruposClientes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_clientes'
        self.columns = [
            "grupo_cliente",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "descricao"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_grupos_clientes.sql', 'r') as file:
            return file.read()

    def deleteDay(self, startDate, endDate):
        ...

    def createTable(self):
        creationQuery = """
            CREATE TABLE IF NOT EXISTS grupos_clientes
            (
                grupo_cliente numeric(15,0),
                formulario_origem numeric(6,0),
                tab_master_origem numeric(6,0),
                reg_master_origem numeric(15,0),
                reg_log_inclusao numeric(15,0),
                descricao character varying(60)
            );
        """
