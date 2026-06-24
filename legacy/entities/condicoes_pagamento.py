from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class CondicoesPagamento(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'condicoes_pagamento'
        self.columns = [
            'condicao_pagamento', 
            'descricao', 
            'venda', 
            'compra', 
            'validar_limite', 
            'sigla', 
            'tipo_condicao_pagamento'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_condicoes_pagamento.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
