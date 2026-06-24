-- biMktNaz: compras-report schema changes
-- Run as a single script (idempotent: IF NOT EXISTS).
-- created_at / updated_at default to now() at insert time.

-- ============================================================
-- 1) Existing tables: ALTER (already present in biMktNaz)
-- ============================================================

-- nf_compra: add columns consumed by the compras report
ALTER TABLE nf_compra ADD COLUMN IF NOT EXISTS movimento         DATE;
ALTER TABLE nf_compra ADD COLUMN IF NOT EXISTS data_hora         TIMESTAMP WITHOUT TIME ZONE;
ALTER TABLE nf_compra ADD COLUMN IF NOT EXISTS formulario_origem NUMERIC;
ALTER TABLE nf_compra ADD COLUMN IF NOT EXISTS tab_master_origem NUMERIC;
ALTER TABLE nf_compra ADD COLUMN IF NOT EXISTS processar         VARCHAR;

-- nf_compra_produtos and pedidos_compras already expose the report columns
-- (nf_compra, operacao_fiscal / pedido_compra, cod_comprador) -> no change needed.

-- ============================================================
-- 2) New tables: CREATE
-- ============================================================

CREATE TABLE IF NOT EXISTS entidades (
    entidade numeric,
    nome varchar(60),
    nome_fantasia varchar(30),
    inscricao_federal varchar(20),
    tipo numeric,
    ativo varchar(1),
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS nf_compra_totais (
    nf_compra_total numeric,
    nf_compra numeric,
    total_produtos numeric,
    total_geral numeric,
    total_descontos numeric,
    total_nf numeric,
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS nf_compra_parcelas (
    nf_compra_parcela numeric,
    nf_compra numeric,
    dias numeric,
    vencimento timestamp,
    percentual numeric,
    valor numeric,
    titulo varchar(15),
    entidade numeric,
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS pedidos_compras_parcelas (
    pedido_compra_parcela numeric,
    pedido_compra numeric,
    dias numeric,
    vencimento timestamp,
    percentual numeric,
    valor numeric,
    parcela numeric,
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

-- NOTE: 'compradores' may already exist in biMktNaz (legacy schema:
-- comprador serial, nome text, codigo_globo, created_at/updated_at CURRENT_TIMESTAMP).
-- IF NOT EXISTS keeps the legacy table; report only needs comprador + nome.
CREATE TABLE IF NOT EXISTS compradores (
    comprador numeric,
    nome varchar(60),
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS operacoes_fiscais (
    operacao_fiscal numeric,
    descricao varchar(255),
    tipo_operacao numeric,
    cfop_interna varchar(5),
    recebimento varchar(1),
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tipos_operacoes (
    tipo_operacao numeric,
    descricao varchar(60),
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS nf_compra_divergencias_entrada (
    registro numeric,
    nf_compra numeric,
    data_hora timestamp,
    pedido_compra numeric,
    bloquear varchar(1),
    aprovacao varchar(1),
    tipo numeric,
    motivo varchar(255),
    created_at timestamp without time zone NOT NULL DEFAULT now(),
    updated_at timestamp without time zone NOT NULL DEFAULT now()
);
