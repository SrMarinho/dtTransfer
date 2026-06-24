from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database, Database

class RazaoPorFornecedores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'razao_por_fornecedores'
        self.columns = [
            'cod_pessoa',
            'nome', 
            'cnpj_cpf',
            'grupo',
            'empresa',
            'filial',
            'data_lancamento',
            'conta_reduzida',
            'descr_conta_rdz',
            'valor',
            'lote',
            'origem',
            'descr_origem',
            'cod_custo',
            'descr_custo',
            'deb_cred'
        ]

    def deleteMonth(self, startDate, endDate):
        try:
            conn = self.toDriver.connection()
            cursor = conn.cursor()
            cursor.execute(f"""
                DELETE 
                FROM
                    {self.name} A
                WHERE
                    A.data_lancamento >= '{startDate}'::date
                    AND A.data_lancamento < '{endDate}'::date;
            """)

            conn.commit()
            cursor.close()
            conn.close()
            logger.info(f"{self.name} - Foram deletados {cursor.rowcount} registro no dia {startDate} ao dia {endDate}.")
        except Exception as e:
            logger.error(f"Erro ao tentar deletar registros da tabela {self.name} entre as datas de {startDate} e {endDate}. - {e}")
            raise e
