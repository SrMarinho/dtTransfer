from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class ClientesDatas(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'clientes_datas'
        self.columns = [
            "entidade",
            "nome",
            "rede",
            "descricao_rede",
            "empresa_usuaria_faturamento",
            "setor",
            "nome_setor",
            "limite_total",
            "data_limite_compra",
            "data_ultima_compra",
            "validade_alvara_sanitario",
            "validade_psicotropico_344",
            "validade_psicotropido_d1",
            "validade_psicotropico_c2",
            "data_publicacao_afe",
            "registo_configuracao",
            "saldo_devedor",
            "vencimento_10_dias_atraso",
            "classificacao",
            "descricao_classificacao",
            "tipo_restricao",
            "grupo_produto",
            "descricao_grupo_produto",
            "limite_disponivel",
            "data_hora_inclusao",
        ]