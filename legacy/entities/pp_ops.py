from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database 

class PpOps(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pp_ops'
        self.columns = [
           'formulario_origem', 
           'tab_master_origem', 
           'reg_master_origem', 
           'registro_procift', 
           'nf_numero', 
           'empresa', 
           'emissao', 
           'operacao_fiscal', 
           'data_hora', 
           'chave_nfe', 
           'usuario', 
           'usuario_nome', 
           'status', 
           'produto', 
           'descricao_produto', 
           'quantidade', 
           'total_produto', 
           'total_produtos', 
           'total_geral', 
           'formulario', 
           'validade'
        ]
    
    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE data_hora::date = '{startDate}';""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
    
    def getQuery(self) -> str:
        with open('sqls/consulta_pp_ops.sql', 'r') as file:
            return file.read()
