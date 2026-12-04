-- Amplia o trigger de nota fiscal para tambem barrar UPDATE com valor liquido negativo.
-- Nao apaga tabelas nem dados. Reutiliza a funcao trava_nf() ja existente.
DROP TRIGGER IF EXISTS trg_nf ON nota_fiscal;
CREATE TRIGGER trg_nf
    BEFORE INSERT OR UPDATE ON nota_fiscal
    FOR EACH ROW EXECUTE FUNCTION trava_nf();
