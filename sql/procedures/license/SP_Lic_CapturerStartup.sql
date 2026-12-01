-- Regenerado tipado desde de329bd:app/modules/license/queries/capturer_startup.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_CapturerStartup
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT Valor, Llave
    FROM ConfiguracionCapturador;
END;
