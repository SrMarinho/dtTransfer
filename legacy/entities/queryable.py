from legacy.config.logger.logging import logger
from abc import ABC, abstractmethod
from io import StringIO
from legacy.factories.database_factory import DatabaseFactory

class Queryable:
    def __init__(self, params):
        self.params = params
        self.fromDB = None
        self.toDB = None
        self._fromDriver = None
        self._toDriver = None
        self.name = None
        self.columns = []
        self.query_path = None

    @property
    def fromDriver(self):
        if not hasattr(self, '_fromDriver') or self._fromDriver is None:
            self._fromDriver = DatabaseFactory.getInstance(self.fromDB)
        return self._fromDriver

    @property
    def toDriver(self):
        if not hasattr(self, '_toDriver') or self._toDriver is None:
            self._toDriver = DatabaseFactory.getInstance(self.toDB)
        return self._toDriver
        
    def getQuery(self) -> str:
        if not self.name:
            raise ValueError("É necessario ter o nome da tabela")

        if not hasattr(self, "query_path") or not self.query_path:
            if isinstance(self.toDB, str):
                self.query_path = f"legacy/sqls/{self.toDB}/consulta_{self.name}.sql"
            else:
                self.query_path = f"legacy/sqls/{self.toDB.value}/consulta_{self.name}.sql"

        try:
            with open(str(self.query_path), 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def insert(self, rows):
        if len(rows) == 0:
            logger.info(f"{self.name} - Sem dados para serem inseridos!")
            return

        try:
            conn = self.toDriver.connection()
            conn.autocommit = False
            cursor = conn.cursor()

            buffer = StringIO()
            expected_columns = len(self.columns)
            separator = "|"  # Separador único

            for i, row in enumerate(rows):
                if len(row) != expected_columns:
                    logger.error(f"{self.name} - Linha com mais colunas do que esperado:\n{row}")
                    continue  # Pula linhas com número errado de colunas

                cleaned_row = []
                for value in row:
                    if value is None or value == '':
                        cleaned_row.append("\\N")
                    else:
                        # Escapa \r, \n, | e agora também \
                        str_value = str(value).replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n").replace("|", "\\|")
                        cleaned_row.append(str_value)
                line = separator.join(cleaned_row)
                buffer.write(line + "\n")
            
            buffer.seek(0)
            cursor.copy_from(
                file=buffer,
                table=self.name,
                sep=separator,
                columns=self.columns,
                null="\\N"
            )
            
            conn.commit()
            cursor.close()
            conn.close()
            
        except Exception as e:
            # conn.rollback()
            logger.error(f"{self.name} - Erro ao inserir dados: {e}")
            raise
        finally:
            buffer.close()
    
    def existsTable(self):
        try:
            conn = self.toDriver.connection()
            cursor = conn.cursor()

            cursor.execute("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s)", (self.name,))
            res = cursor.fetchone()[0]

            cursor.close()
            conn.close()

            return res
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar checkar se a tabela existe.")
    
    def truncate(self):
        try:
            
            conn = self.toDriver.connection()
            cursor = conn.cursor()

            cursor.execute(f"TRUNCATE TABLE {self.name};")

            conn.commit()

            cursor.close()
            conn.close()

            logger.info(f"{self.name} - O truncamento da tabela foi bem-sucedido.")
        except Exception as e:
            logger.error(f"Erro ao truncar tabela {self.name}.")

    def deleteDay(self, startDate, endDate):
        ...

    
    def createTable(self):
        ...