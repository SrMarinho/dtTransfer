from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class MotivosValidacoesPedidosVendas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'motivos_validacoes_pedidos_vendas'
        self.columns = [
            "motivo_validacao",
            "descricao",
            "tipo_motivo",
            "rejeicao",
            "motivo_nao_atendimento_b2b"
        ]
