from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class DadosColaboradores(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.SENIOR
        self.toDB = Database.BISENIOR
        self.name = 'dados_colaboradores'
        self.columns = [
            'numcad', 
            'nome_filial', 
            'uf', 
            'data_admissao', 
            'duracao_contrato', 
            'cod_centrocusto', 
            'nome_centrocusto', 
            'num_local', 
            'nome_local', 
            'data_alteracao_salarial', 
            'motivo_prom_salarial', 
            'nome_motivo_prom', 
            'cargo', 
            'nome_cargo', 
            'sexo', 
            'cod_raca', 
            'nome_raca', 
            'cod_graduacao', 
            'graduacao', 
            'data_nascimento', 
            'deficiente', 
            'cod_deficiencia', 
            'tipo_deficiencia', 
            'data_demissao', 
            'causa_demissao', 
            'cod_situacao', 
            'situacao'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_dados_colaboradores.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e
