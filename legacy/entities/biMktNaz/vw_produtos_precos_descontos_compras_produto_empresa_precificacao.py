from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class VwProdutosPrecosDescontosComprasProdutoEmpresaPrecificac(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'vw_produtos_precos_descontos_compras_produto_empresa_precificac'
        self.columns = [
            "produto",
            "entidade",
            "referencia",
            "percentual_desconto",
            "valor_unitario",
            "fornecedor_desconto",
            "quantidade_minima",
            "tipo",
            "percentual_repasse",
            "pratica_desconto_cascata",
            "empresa",
            "tipo_fornecedor",
            "data_validade_ini",
            "data_validade_fim"
        ]
