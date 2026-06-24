from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Venda(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'venda'
        self.columns = [
            "codigo_cliente",
            "cnpj",
            "codigo_produto",
            "ean",
            "valor_bruto",
            "valor_liquido",
            "unidade_vendida",
            "data_emissao",
            "nota_fiscal",
            "unidade",
            "bonificacao",
            "tipo_nota",
            "registro_procfit",
            "desconto",
            "repasse",
            "suframa",
            "desconto_financeiro",
            "desconto_arquivo",
            "desconto_industria",
            "desconto_distribuidora",
            "desconto_industria_excecao",
            "desconto_distribuidora_excecao",
            "tipo_acao_desconto"
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_venda.sql', 'r') as file:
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
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e