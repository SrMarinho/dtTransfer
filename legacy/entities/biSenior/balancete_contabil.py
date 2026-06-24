from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database 

class BalanceteContabil(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'balancete_contabil'
        self.columns = [
            "empresa",
            "data_lancamento",
            "fil_erp",
            "fil_sis_origem",
            "nome_filial",
            "grupo",
            "descr_grupo",
            "classificacao",
            "mascara",
            "conta",
            "descr_conta",
            "salant",
            "debmes",
            "cremes",
            "salmes",
            "movimento"
        ]

    def deleteMonth(self, startDate, endDate):
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_lancamento::date BETWEEN '{startDate}' AND '{endDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate} ao dia {endDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
