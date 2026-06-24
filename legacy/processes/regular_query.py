from datetime import *
from legacy.processes.process import Process
from legacy.factories.queryable_factory import QueryableFactory
from legacy.factories.database_factory import DatabaseFactory
from legacy.factories.database_driver_factory import DatabaseDriverFactory
import legacy.processes as init
import time
from legacy.config.logger.logging import logger
from legacy.config.databases.fake_database import FakeDatabaseDriver

class RegularQuery(Process):
    def __init__(self, params):
        self.params = params
        self.insertedRows = 0

    def calculateSize(self, rows):
        total_bytes = 0
        for row in rows:
            cleaned_row = [
                "\\N" if value is None else str(value).replace("\r", "\\r").replace("\n", "\\n")
                for value in row
            ]
            line = ";".join(cleaned_row) + "\n"
            total_bytes += len(line.encode('utf-8'))
        
        tamanho_mb = (total_bytes / 1024) / 1024 if rows else 0
        return tamanho_mb

    def _getTableInstance(self):
        return QueryableFactory.getInstance(self.params['table'], self.params)
    
    def run(self):
        table = self._getTableInstance()
        try:

            logger.info(f"{table.name} - Processo iniciado!")

            originalQuery = table.getQuery()

            fromConnection = table.fromDriver.connection()

            fromCursor = fromConnection.cursor()
            fromCursor.execute(originalQuery)

            if "truncate" in self.params:
                if self.params["truncate"]:
                    table.truncate()

            numOfRows = 0

            sizeInMB = 0
            logger.info(f"{table.name} - Inserindo dados...")
            startTime = time.time()
            while True:
                rows = fromCursor.fetchmany(init.ROWSNUM)
                if not rows:
                    break
                
                sizeInMB += self.calculateSize(rows)
                numOfRows += len(rows)

                table.insert(rows)

            fromCursor.close()
            fromConnection.close()
            
            endTime = time.time()
            totalTime = endTime - startTime
            
            logger.info(f"{table.name} - Processo finalizado com sucesso!")
            logger.info(f"{table.name} - Foram inseridas {numOfRows} em {totalTime:.2f} segundo(s).")
            if (not totalTime):
                logger.debug(f"{table.name} - Velocidade de 0 itens por segundo.")
            else:
                logger.debug(f"{table.name} - Velocidade de {(numOfRows / totalTime):.2f} itens por segundo.")
            logger.debug(f"{table.name} - Tamanho dos dados: {sizeInMB:.2f}MB")
            return True
        except Exception as e:
            logger.error(f"{table.name} - {e}")
            raise e
