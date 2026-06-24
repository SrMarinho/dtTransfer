from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 
from legacy.config.databases.biMktNaz import BiMktNaz

class Produto(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'produto'
        self.columns = [
            "codigo_produto",
            "ean",
            "dum",
            "descricao",
            "familia",
            "molecula",
            "franquia",
            "categoria",
            "classificacao",
            "situacao",
            "curva",
            "legenda",
            "embalagem",
            "laboratorio_id",
            "grupo_produto",
            "subgrupo_produto",
            "situacao_compra",
            "produto_resumo",
            "produto_resumo_descricao",
            "preco_monitorado",
            "cst_origem",
            "grupo_tributario",
            "grupo_tributario_entrada",
            "grupo_tributario_importados",
            "ncm",
            "codigo_cest",
            "classe_produto",
            "secao_produto",
            "fabricante",
            "classe_produto_descricao",
            "secao_produto_descricao",
            "fabricante_produto_descricao",
            "marca",
            "marca_descricao",
            "dimensao_altura",
            "dimensao_profundidade",
            "dimensao_largura",
            "peso_bruto",
            "peso_liquido"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_produto.sql', 'r') as file:
            return file.read()
