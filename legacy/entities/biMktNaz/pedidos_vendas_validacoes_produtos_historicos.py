from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class PedidosVendasValidacoesProdutosHistoricos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'pedidos_vendas_validacoes_produtos_historicos'
        self.columns = [
            "pedido_venda_validacao_produto_historico",
            "pedido_venda_validacao_produto",
            "pedido_venda_validacao",
            "referencia",
            "produto",
            "quantidade",
            "unidade_medida",
            "valor_unitario",
            "desconto",
            "tipo_desconto_condicao_comercial",
            "total_desconto",
            "total_produto",
            "peso_bruto",
            "peso_liquido",
            "icms_st_valor",
            "estoque_saldo",
            "valor_frete",
            "quantidade_atendida",
            "configuracao_ol",
            "desconto_distribuidora",
            "repasse",
            "tipo_acao_desconto",
            "ean",
            "valor_unitario_base",
            "desconto_industria",
            "desconto_industria_excecao",
            "desconto_distribuidora_excecao",
            "desconto_arquivo",
            "motivo",
            "valor_unitario_base_repasse",
            "operacao_fiscal",
            "configuracao_ol_excecao",
            "desconto_financeiro",
            "motivo_layout_edi",
            "tabela_desconto",
            "tipo_regra_excecao",
            "desconto_ajuste",
            "total_desconto_ajuste",
            "total_produto_ajuste",
            "repasse_ajuste",
            "desconto_financeiro_ajuste",
            "desconto_arquivo_ajuste",
            "quantidade_digitada",
            "integracao_promocao_gsk_resultado",
            "alterou_preco",
            "centro_estoque",
            "integracao_promocao_bigdata",
            "desconto_arquivo_original",
            "integracao_apontador_resultado"
        ]