from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class NfCompraDevolucoesProdutos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'nf_compra_devolucoes_produtos'
        self.columns = [
            'nf_compra_devolucoes', 
            'pedido_compra', 
            'pedido_compra_produto', 
            'referencia', 
            'produto', 
            'quantidade', 
            'unidade_medida', 
            'valor_unitario', 
            'desconto', 
            'total_desconto', 
            'total_produto', 
            'lote', 
            'validade', 
            'nf_compra_produto'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_nf_compra_devolucoes_produtos.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
