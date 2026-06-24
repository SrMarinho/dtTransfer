from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesPedidosVendasClientes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_pedidos_vendas_clientes'
        self.columns = [
            'restricao_pedido_venda_cliente', 
            'restricao_pedido_venda', 
            'codigo_cliente', 
            'codigo_grupo', 
            'codigo_rede', 
            'tipo_restricao', 
            'descricao', 
            'empresa'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_pedidos_vendas_clientes.sql', 'r') as file:
            return file.read()
