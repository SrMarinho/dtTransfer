from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database
from legacy.config.logger.logging import logger

class TitulosReceber(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'titulos_receber'
        self.columns = ['empresa_id', 'filial_id', 'tipo_titulo_id', 'numero_titulo', 'codigo_transacao', 'codigo_serie_nf', 'numero_nf', 'data_emissao', 'data_vencimento_original', 'data_pagamento_previsto', 'data_ultimo_pagamento', 'portador_id', 'carteira_id', 'cliente_id', 'representante_id', 'numero_contrato', 'status_titulo', 'valor_original', 'valor_aberto', 'percentual_multa', 'percentual_juros', 'tipo_juros', 'valor_desconto']

    def deleteMonth(self, startDate, endDate):
        self.deleteDay(startDate, endDate)

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros de {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM {} WHERE data_vencimento_original >= %s AND data_vencimento_original < %s".format(self.name),
                        (startDate, endDate)
                    )
            logger.info(f"{self.name} - Registros apagados com sucesso em {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao apagar registros em {startDate}! - {e}")
            raise e
