-- Regenerado tipado desde de329bd:app/modules/license/queries/upsert_ecuador_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpsertEcuadorSetting
    @p1 varchar(100) = NULL,
    @p2 varchar(max) = NULL
WITH ENCRYPTION
AS
BEGIN
    DECLARE @Key varchar(100) = @p1, @Value varchar(max) = @p2;
    IF EXISTS (SELECT 1 FROM dbo.ConfiguracionCapturador WITH (UPDLOCK, HOLDLOCK) WHERE Llave = @Key)
        UPDATE dbo.ConfiguracionCapturador SET Valor = @Value WHERE Llave = @Key;
    ELSE
        INSERT INTO dbo.ConfiguracionCapturador (Llave, Valor) VALUES (@Key, @Value);
END;
