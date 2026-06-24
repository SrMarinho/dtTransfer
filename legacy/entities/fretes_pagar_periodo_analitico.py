from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class FretesPagarPeriodoAnalitico(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'fretes_pagar_periodo_analitico'
        self.columns = [
            'frete_pagar_transportadora', 'empresa', 'nome_empresa', 
            'transportadora', 'nome_transportadora', 'nota_despacho', 
            'num_romaneio', 'data_embarque', 'nf_faturamento', 
            'nf_numero', 'nf_serie', 'id_nota', 'entidade_cliente', 
            'nome_cliente', 'emissao_nf', 'data_bipagem', 'total_nf', 
            'total_produtos', 'volumes_nf', 'rota', 'frete_contrato', 
            'descricao_contrato', 'percentual_pagamento', 'tipo_calculo', 
            'valor_frete', 'id_autorizacao_pagamento', 'cont', 'status'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_fretes_pagar_periodo_analitico.sql', 'r') as file:
            return file.read()

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"DELETE FROM {self.name} A WHERE A.data_embarque::DATE = '{startDate}'::DATE;")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
