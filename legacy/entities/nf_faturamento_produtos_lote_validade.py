from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class NfFaturamentoProdutosLoteValidade(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'nf_faturamento_produtos_lote_validade'
        self.columns = [
            'nf_faturamento', 
            'lote', 
            'validade', 
            'produto', 
            'quantidade', 
            'movimento'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_nf_faturamento_produtos_lote_validade.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE movimento::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e