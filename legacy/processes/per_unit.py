import time
from legacy.processes.process import Process
from legacy.factories.queryable_factory import QueryableFactory
from legacy.factories.database_factory import DatabaseFactory
from legacy.factories.database_driver_factory import DatabaseDriverFactory
from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
import legacy.processes as init
from legacy.config.databases.fake_database import FakeDatabaseDriver


class PerUnit(Process):
    def __init__(self, params):
        self.params = params
        self.insertedRows = 0
        self.query = None
    
    def _validateParams(self, params: dict):
        if "table" not in params:
            raise ValueError("É necessário passar uma tabela no parametro '+table'")

        if "unit" not in params:
            raise ValueError("É necessário passar o parametro '+unit'")

        try:
            params["unit"] = int(params["unit"])
        except ValueError as e:
            raise TypeError("É necessário passar um inteiro no parametro '+unit'")

    def _oneUnit(self, table: Queryable, unit: int):
        with table.fromDriver.connection() as fromConnection:
            self._insertion(fromConnection, table, unit)
            fromConnection.commit()
            
    def _insertion(self, connection, table: Queryable, unit: int):
        logger.info(f"{table.name} - Inserindo linhas na tabela da unidade {unit}...")
        with connection.cursor() as cursor:
            query = str(table.getQuery()).replace('REPLACE_UNIT_HERE', str(unit))
            cursor.execute(query)
            while True:
                rows = cursor.fetchmany(init.ROWSNUM)
                if not rows:
                    break

                try:
                    table.insert(rows)
                except Exception as e:
                    logger.info(e)
                else:
                    self.insertedRows += len(rows)
        

    def run(self):

        try:
            self._validateParams(self.params)
        except Exception as e:
            logger.error(f"{e}")
            raise e

        unit = self.params['unit']
        tableName = self.params['table']

        table = QueryableFactory.getInstance(tableName, self.params)

        start_time = time.time()

        try:
            self._oneUnit(table, unit) 
        except Exception as e:
            logger.error(f"{table.name} - {e}")
            raise e

        end_time = time.time()
        totalTime = end_time - start_time

        logger.info(f"{table.name} - Processo finalizado!")
        logger.debug(f"{table.name} - Tempo de execução: {totalTime:.2f} segundos")
        logger.debug(f"{table.name} - Total de itens inseridos: {self.insertedRows} itens")
        if (totalTime):
            logger.debug(f"{table.name} - Itens inseridos por segundo: {(self.insertedRows / totalTime):.2f}")
        else:
            logger.debug(f"{table.name} - Itens inseridos por segundo: 0")