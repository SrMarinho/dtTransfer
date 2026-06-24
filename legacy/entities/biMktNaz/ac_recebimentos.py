from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class AcRecebimentos(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'ac_recebimentos'
        self.columns = [
            "ac_recebimento",
            "formulario_origem",
            "tab_master_origem",
            "reg_master_origem",
            "reg_log_inclusao",
            "registro_controle",
            "registro_controle_ii",
            "empresa",
            "numero_documento",
            "emissao",
            "valor",
            "vencimento",
            "entidade",
            "origem_controle",
            "pedido_compra",
            "acordo_comercial",
            "fabricante_divisao",
            "cash_receipt_id",
            "ac_tipo_recebimento",
            "grupo_economico_conta",
            "objeto_controle",
        ]
