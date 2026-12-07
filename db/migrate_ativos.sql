-- Execute uma vez antes de importar ativos em uma instalação existente.
-- Não apaga registros existentes. Confirme sua origem antes de classificar dados legados.
ALTER TABLE servidores ADD COLUMN IF NOT EXISTS situacao TEXT NOT NULL DEFAULT 'aposentado';
CREATE INDEX IF NOT EXISTS ix_servidores_uf ON servidores (uf);
