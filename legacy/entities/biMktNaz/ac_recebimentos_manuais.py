from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcRecebimentosManuais(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_recebimentos_manuais'
        self.columns = [
            "ac_recebimento_manual",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "data_hora",
            "descricao",
            "empresa",
            "valor",
            "emissao",
            "vencimento",
            "entidade",
            "codigo_oracle",
            "ac_tipo_recebimento",
            "cash_receipt_id",
            "fabricante_divisao",
            "ac_provisao_receber",
            "marca_entidade",
            "grupo_economico_conta",
            "numero_documento_deposito",
            "objeto_controle",
            "modalidade_credito",
        ]
