from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database 

class TitulosPorPortadorCpCr(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'titulos_por_portador_cp_cr'
        self.columns = [
            "tipo_descricao",
            "empresa",
            "fil_erp",
            "fil_sis_origem",
            "nome_filial_origem",
            "data_provavel_pg",
            "portador",
            "nome_portador",
            "carteira",
            "nome_carteira",
            "cod_cliente",
            "nome_cliente",
            "grupo_empresa",
            "nome_gp_emp",
            "titulo",
            "tipo",
            "representante",
            "contrato",
            "valor_original",
            "valor_aberto",
            "perc_multa",
            "perc_juros",
            "tipo_juros",
            "desconto",
            "valor_liq",
        ]

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_provavel_pg::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
