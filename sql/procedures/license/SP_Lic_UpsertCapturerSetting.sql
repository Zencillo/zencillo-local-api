-- Regenerado tipado desde de329bd:app/modules/license/queries/upsert_capturer_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpsertCapturerSetting
    @p1 varchar(100) = NULL,
    @p2 varchar(max) = NULL,
    @p3 varchar(100) = NULL,
    @p4 varchar(100) = NULL,
    @p5 varchar(max) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF EXISTS (SELECT 1 FROM dbo.ConfiguracionCapturador WHERE LLAVE = @p1)
    BEGIN
        UPDATE dbo.ConfiguracionCapturador
        SET VALOR = @p2
        WHERE LLAVE = @p3;
    END
    ELSE
    BEGIN
        INSERT INTO dbo.ConfiguracionCapturador (LLAVE, VALOR)
        VALUES (@p4, @p5);
    END;
END;
