from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class Produtos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BINAZARIA
        self.name = 'produtos'
        self.columns = [
            "produto",
            "ean",
            "descricao",
            "unidade_medida",
            "unidade_medida_fator",
            "fator_embalagem",
            "embalagem_industria",
            "clas_prod_est",
            "sessao_prod",
            "grupo_produto",
            "sub_grupo_prod",
            "classe_prod",
            "fabricante",
            "cd_marca",
            "marca",
            "sts_prod",
            "sts_prod_compra",
            "comprador",
            "legenda",
            "divisao",
            "prod_resumo"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/biNazaria/consulta_produtos.sql', 'r') as file:
            return file.read()
