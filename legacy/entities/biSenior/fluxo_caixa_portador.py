from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database

class FluxoCaixaPortador(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'fluxo_caixa_portador'
        self.columns = [
            'tipo',
            'empresa',
            'filiaal_epr',
            'filial_sist_origem',
            'nome_filial',
            'data_emissao',
            'vencimento_original',
            'data_provavel_pagt',
            'ultimo_pagt',
            'portador',
            'descricao_portador',
            'carteira',
            'descricao_carteira',
            'cod_cliente',
            'nome_fantasia_cliente',
            'grupo_empresa',
            'nome_grupo_empresa',
            'nota',
            'titulo',
            'tipo_titulo',
            'descricao_tipo_titulo',
            'cod_representante',
            'num_contrato',
            'situacao_titulo',
            'valor_original',
            'valor_aberto',
            'perc_multa',
            'perc_juros',
            'tipo_juros',
            'desconto',
            'valor_liq',
            'transacao_nota_produto',
            'transacao_nota_servico',
            'cfop_nota',
            'descricao_cfop',
            'aplicacao_operacao',
            'transacao_titulo',
            'descricao_transacao_titulo',
        ]

    def deleteDay(self, startDate, endDate):
        logger.info(f"{self.name} - Apagando registros no dia {startDate}...")
        try:
            with self.toDriver.connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(f"""DELETE FROM {self.name} WHERE vencimento_original::date = '{startDate}'::date;""")
                logger.info(f"{self.name} - Registros apagados com sucesso no dia {startDate}!")
        except Exception as e:
            logger.error(f"{self.name} - Erro ao tentar apagar registros no dia {startDate}! - {str(e)}")
            raise e
