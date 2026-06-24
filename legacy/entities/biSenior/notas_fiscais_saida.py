from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database
from legacy.config.logger.logging import logger

class NotasFiscaisSaida(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'notas_fiscais_saida'
        self.columns = ['empresa_id', 'filial_id', 'codigo_serie_nf', 'numero_nf', 'data_emissao', 'codigo_transacao_produto', 'codigo_transacao_servico']

    def deleteMonth(self, startDate, endDate):
        self.deleteDay(startDate, endDate)

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros de {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM {} WHERE data_emissao >= %s AND data_emissao < %s".format(self.name),
                        (startDate, endDate)
                    )
            logger.info(f"{self.name} - Registros apagados com sucesso em {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao apagar registros em {startDate}! - {e}")
            raise e
