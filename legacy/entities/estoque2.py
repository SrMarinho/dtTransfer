from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Estoque2(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.BIMKTNAZ
        self.toDB = Database.NEWBIMKTNAZ
        self.name = 'estoque'
        self.columns = [
            "empresa",
            "produto",
            "estoque_saldo",
            "preco_venda",
            "data",
            "created_at",
            "pedidos_saldo",
            "saldo_total",
            "situacao_produto",
            "legenda",
            "situacao_compra"
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_estoque2.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e