from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class FolhaControladoria(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'folha_controladoria'
        self.columns = [
            "empresa",
            "filial",
            "nome_filial",
            "data_lancamento",
            "cod_opcao_contabilidade",
            "opcao_contabilidade",
            "cod_historico",
            "valor",
            "cod_custo",
            "descr_custo",
            "codred_debito",
            "codred_credito",
            "descr_cod_lig_conta_contabil",
            "debcre",
            "lote_contabil"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_folha_controladoria.sql', 'r') as file:
            return file.read()

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("DELETE FROM {} A WHERE A.data_lancamento = TO_CHAR('{}'::DATE, 'DD/MM/YYYY');".format(self.name, startDate))
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e

    def createTable(self):
        creationQuery = """
            CREATE TABLE folha_controladoria (
                empresa INTEGER,
                filial INTEGER,
                nome_filial VARCHAR(40),
                data_lancamento VARCHAR(10),
                cod_opcao_contabilidade INTEGER,
                opcao_contabilidade VARCHAR(24),
                cod_historico INTEGER,
                valor NUMERIC(14,2),
                cod_custo VARCHAR(18),
                descr_custo VARCHAR(80),
                codred_debito INTEGER,
                codred_credito INTEGER,
                descr_cod_lig_conta_contabil VARCHAR(100),
                debcre VARCHAR(1),
                lote_contabil INTEGER
            );
        """
