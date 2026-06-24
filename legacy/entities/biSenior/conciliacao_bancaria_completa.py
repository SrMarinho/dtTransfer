from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database 

class ConciliacaoBancariaCompleta(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'conciliacao_bancaria_completa'
        self.columns = [
            "empresa",
            "tipo_descricao",
            "fil_erp",
            "fil_sist_origem",
            "nome_filial",
            "conta",
            "cod_tip_conta",
            "nome_tip_conta",
            "dat_mov",
            "dat_lib",
            "fornecedor",
            "transacao",
            "descricao_transacao",
            "historico",
            "vlrmov",
            "debcre",
            "seq_concil",
            "dat_conc_registro",
            "situacao_conciliacao"
        ]

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE dat_mov::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
