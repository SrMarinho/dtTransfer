import pyodbc
from legacy.config.databases.connections.database import Database

class SqlserverDB(Database):
    def __init__(self):
        ...

    def connection(self, dbname, user, password, host='127.0.0.1', port='1433'):
        try:
            return pyodbc.connect(
                f"""DRIVER={{ODBC Driver 18 for SQL Server}};
                SERVER={host},{port};
                DATABASE={dbname};
                UID={user};
                PWD={password};
                TrustServerCertificate=yes;
                """
            )
        except Exception:
            import pymssql
            return pymssql.connect(
                server=host,
                port=int(port),
                database=dbname,
                user=user,
                password=password,
            )

    def getCursor(self):
        return self.connection.cursor()
    
    @staticmethod
    def insertValues(cur, sql, argslist, template = None, page_size: int = 100, fetch: bool = False):
        raise NotImplementedError(f"Metodo de inserção para {__name__}")