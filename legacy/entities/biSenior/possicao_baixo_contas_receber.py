from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class PossicaoBaixoContasReceber(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'possicao_baixo_contas_receber'
        self.columns = [
            "datdoc",
            "qtd_extr",
            "valor_extr",
            "qtd_mov",
            "valor_mov",
            "diferenca"
        ]

    def deleteMonth(self, startDate, endDate):
        try:
            conn = self.toDriver.connection()
            cursor = conn.cursor()
            cursor.execute(f"""
                DELETE 
                FROM
                    {self.name} A
                WHERE
                    A.datdoc >= '{startDate}'::date
                    AND A.datdoc < '{endDate}'::date;
            """)

            conn.commit()
            cursor.close()
            conn.close()
            logger.info(f"{self.name} - Foram deletados {cursor.rowcount} registro no dia {startDate} ao dia {endDate}.")
        except Exception as e:
            logger.error(f"Erro ao tentar deletar registros da tabela {self.name} entre as datas de {startDate} e {endDate}. - {e}")
            raise e
