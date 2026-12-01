-- Regenerado tipado desde de329bd:app/modules/license/queries/delete_certifier_setting.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_DeleteCertifierSetting
    @p1 varchar(100) = NULL
WITH ENCRYPTION
AS
BEGIN
    DELETE FROM dbo.ConfiguracionCapturador WHERE Llave = @p1 AND Llave = 'DATOS_CERTIFICADOR_GTM';
END;
