from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class TitulosContasPagar(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'titulos_contas_pagar'
        self.columns = [
            'empresa', 'titulo', 'seq_mov', 'tipo_titulo', 'fornecedor', 'cnpj_cpf_fornecedor',
            'filial', 'situacao', 'cfop', 'nf_entrada', 'chave_eletronica', 'vencimento',
            'ultimo_pagamento', 'entrada', 'valor_original', 'valor_aberto', 'valor_movimento',
            'nome_fornecedor', 'emissao', 'vencimento_original', 'data_movimento', 'data_pagamento',
            'juros', 'multa', 'encargos', 'acrescimos', 'descontos', 'outros_descontos',
            'grupo_empresa', 'transacao', 'tipo_transacao', 'descricao', 'serie_nf_entrada',
            'tipimp', 'tipo_imposto', 'per_desconto', 'portador', 'nome_portador',
            'cod_custo', 'descr_custo', 'valor_rateio', 'observacao', 'forn_compra'
        ]

    def getQuery(self) -> str:
        with open('sqls/consulta_titulos_contas_pagar.sql', 'r') as file:
            return file.read()

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"DELETE FROM {self.name} A WHERE A.entrada::date = '{startDate}'::date;")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}!")
            raise e
