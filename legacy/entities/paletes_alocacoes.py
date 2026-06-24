from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class PaletesAlocacoes(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'paletes_alocacoes'
        self.columns = [
            'palete_barras', 
            'data_hora', 
            'codigo_localizador', 
            'alocar_piking', 
            'recebimento_lancamento', 
            'centro_estoque', 
            'palete_alocacao_coletor', 
            'recebimento', 
            'tarefa', 
            'quantidade', 
            'produto', 
            'lote_validade', 
            'cracha'
        ]
    
    def getQuery(self) -> str:
        try:
            with open('sqls/consulta_paletes_alocacoes.sql', 'r') as file:
                return file.read()
        except Exception as e:
            raise e