from datetime import date, timedelta
from legacy.processes.process import Process
from legacy.factories.queryable_factory import QueryableFactory
import legacy.processes as init
import time
import threading
from legacy.config.logger.logging import logger


class DateRange(Process):
    def __init__(self, params):
        self.params = params
        self.insertedRows = 0
        self.start_time = time.time()
        self.chunks_list = []
        self.lock = threading.Lock()

    def oneChunk(self, table, originalQuery, chunk_start, chunk_end):
        tries = 0
        try:
            connection = None
            while connection is None:
                try:
                    connection = table.fromDriver.connection()
                except Exception as e:
                    if tries >= 3:
                        logger.error(f"{table.name} - não foi possível estabelecer conexão. Encerrando chunk {chunk_start}/{chunk_end}")
                        return
                    tries += 1
                    time.sleep(30 * tries)
                    logger.warning(f"{table.name} - Erro ao criar conexão, tentando em {30 * tries}s")
                    logger.debug(f"{table.name} - {str(e)}")

            logger.info(f"{table.name} - Processando intervalo {chunk_start} → {chunk_end}...")
            table.deleteDay(str(chunk_start), str(chunk_end))

            currentQuery = (
                originalQuery
                .replace('REPLACE_START_DATE', str(chunk_start))
                .replace('REPLACE_END_DATE', str(chunk_end))
            )

            if self.params.get('showQuery', 'False').lower() == 'true':
                logger.debug(f"{table.name} - {currentQuery}")

            fromCursor = connection.cursor()
            fromCursor.execute(currentQuery)

            while fromCursor.description is None:
                if not fromCursor.nextset():
                    break

            totalRows = 0
            logger.debug(f"{table.name} - Inserindo chunk {chunk_start} → {chunk_end}...")
            start_time = time.time()

            while True:
                rows = fromCursor.fetchmany(init.ROWSNUM)
                if not rows:
                    break
                with self.lock:
                    self.insertedRows += len(rows)
                totalRows += len(rows)
                table.insert(rows)

            connection.commit()

            logger.info(f"{table.name} - Linhas inseridas no chunk {chunk_start}/{chunk_end}: {totalRows}")
            totalTime = time.time() - start_time
            if not totalTime:
                logger.debug(f"{table.name} - Itens por segundo: 0")
            else:
                logger.debug(f"{table.name} - Itens por segundo: {(totalRows / totalTime):.2f}")

            fromCursor.close()
            connection.close()
        except Exception as e:
            logger.error(f"{table.name} - {str(e)}")

    def get_next_chunk(self):
        with self.lock:
            if self.chunks_list:
                return self.chunks_list.pop(0)
            return None

    def worker(self, table, originalQuery):
        while True:
            chunk = self.get_next_chunk()
            if chunk is None:
                break
            self.oneChunk(table, originalQuery, chunk[0], chunk[1])

    def run(self):
        table = QueryableFactory.getInstance(self.params['table'], self.params)

        logger.info(f"{table.name} - Processo iniciado!")

        originalQuery = table.getQuery()

        if self.params.get('truncate', False):
            table.truncate()

        current = date.fromisoformat(self.params['start_date'])
        end = date.fromisoformat(self.params['end_date'])
        interval = int(self.params.get('interval', 1))  # default: 1 dia

        while current < end:
            next_chunk = min(current + timedelta(days=interval), end)
            self.chunks_list.append((current, next_chunk))
            current = next_chunk

        threadsNum = init.THREADSNUM
        if 'threads' in self.params:
            try:
                threadsNum = int(self.params['threads'])
            except Exception:
                logger.debug(f"{table.name} - O valor em threads deve ser um inteiro.")

        threads = []
        for _ in range(threadsNum):
            thread = threading.Thread(target=self.worker, args=(table, originalQuery))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        end_time = time.time()
        totalTime = end_time - self.start_time

        logger.info(f"{table.name} - Processo finalizado!")
        logger.debug(f"{table.name} - Tempo de execução: {totalTime:.2f} segundos")
        logger.info(f"{table.name} - Total de itens inseridos: {self.insertedRows} itens")
        if not totalTime:
            logger.debug(f"{table.name} - Itens por segundo: 0")
        else:
            logger.debug(f"{table.name} - Itens por segundo: {(self.insertedRows / totalTime):.2f}")
