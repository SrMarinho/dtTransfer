from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class NotaFiscal(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'nota_fiscal'
        self.columns = [
            "unidade",
            "nota_fiscal",
            "data_emissao",
            "tipo_nota",
            "vendedor",
            "setor",
            "codigo_cliente",
            "data_pedido",
            "pedido_venda",
            "origem_venda_canal",
            "origem_venda_canal_descricao",
            "apontador",
            "status_nota",
            "dt_liberacao"
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/biMktNaz/consulta_nota_fiscal.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_emissao::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}! - {e}")
            raise e