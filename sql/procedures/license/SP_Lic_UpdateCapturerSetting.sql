-- Regenerado tipado desde de329bd:app/modules/license/queries/update_capturer_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpdateCapturerSetting
    @p1 varchar(max) = NULL,
    @p2 varchar(100) = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.ConfiguracionCapturador SET Valor = @p1 WHERE Llave = @p2;
END;
