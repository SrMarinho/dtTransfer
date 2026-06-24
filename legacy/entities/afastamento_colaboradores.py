from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class AfastamentoColaboradores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'afastamento_colaboradores'
        self.columns = [
            'data_afastamento',
            'empresa',
            'cod_filial',
            'nome_filial',
            'uf',
            'tipo',
            'nome_tipo',
            'matricula',
            'situacao',
            'desc_situacao',
            'qta_dias',
            'cid10',
            'desc_cid10',
            'cid10_subgrupo',
            'desc_cid10_subgrupo'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_afastamento_colaboradores.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_afastamento::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}! - {str(e)}")
            raise e