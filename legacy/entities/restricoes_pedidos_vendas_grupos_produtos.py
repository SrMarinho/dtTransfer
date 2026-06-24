from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class RestricoesPedidosVendasGruposProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'restricoes_pedidos_vendas_grupos_produtos'
        self.columns = [
            'restricao_pedido_venda_grupo_produto', 
            'restricao_pedido_venda', 
            'grupo_produto', 
            'tipo_restricao'
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_restricoes_pedidos_vendas_grupos_produtos.sql', 'r') as file:
            return file.read()