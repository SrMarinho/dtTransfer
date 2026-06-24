from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class PedidosCompras(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pedidos_compras'
        self.columns = [
            'unidade', 
            'pedido_compra', 
            'entidade', 
            'data_pedido', 
            'data_entrega', 
            'cod_comprador', 
            'condicao_pagamento', 
            'tipo_pedido_compra', 
            'unidade_destino_crossdocking'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_pedidos_compras.sql', 'r') as file:
            return file.read()