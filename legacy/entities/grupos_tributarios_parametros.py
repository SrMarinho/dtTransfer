from legacy.config.logger.logging import logger
from legacy.entities.queryable import Queryable
from legacy.factories.database_factory import Database 

class GruposTributariosParametros(Queryable):
    def __init__(self, params):
        self.params = params
        self.fromDB = Database.PBSNAZARIADADOS
        self.toDB = Database.BIMKTNAZ
        self.name = 'grupos_tributarios_parametros'
        self.columns = [
            "grupo_tributario_parametro",
            "grupo_tributario",
            "grupo_local",
            "tipo_icms",
            "situacao_tributaria",
            "aliquota_icms",
            "icms_substituto",
            "iva",
            "iva_ajustado",
            "observacao_fiscal",
            "aliquota_icms_decreto_35346",
            "operacao_fiscal",
            "estado_origem",
            "estado_destino",
            "fator_reducao_st",
            "icms_reducao_base",
            "situacao_tributaria_ipi",
            "tipo_ipi",
            "aliquota_ipi",
            "ipi_reducao_base",
            "situacao_tributaria_pis",
            "aliquota_pis",
            "situacao_tributaria_cofins",
            "aliquota_cofins",
            "pis_cofins_tributado",
            "carga_tributos_lei12741",
            "tipo_icms_transf",
            "calc_base_icms_normal",
            "calc_base_icms_st",
            "calc_reducao_base_icms",
            "calc_base_icms_st_retido",
            "icms_isento",
            "icms_outros",
            "tipo_grupo_tributario",
            "situacao_tributaria_transf",
            "realiza_operacao_crossdocking",
            "margem_crossdoking",
            "aliquota_icms_suframa",
            "icms_aliquota_fpobreza",
            "aliquota_despesas_st",
            "aliquota_ma_st_apuracao",
            # "aliquota_repasse",
            "repasse_aliquota",
            "tipo_escrituracao",
            "situacao_tributaria_preco_tabelado",
            "icms_aliquota_fpobreza_st",
            "aliquota_icms_desonerado",
            "icms_regime_precificacao",
            "aplicar_alteracao_cfop",
            "cal_icms_st_valor_liq",
            "inativo",
            "icms_aliquota_desonerado",
            "tipo_icms_desonerado"
        ]
    
    def getQuery(self) -> str:
        with open('sqls/consulta_grupos_tributarios_parametros.sql', 'r') as file:
            return file.read()
