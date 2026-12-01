-- Regenerado tipado desde de329bd:app/modules/license/queries/refresh_capturer.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_RefreshCapturer
    @p1 xml = NULL
WITH ENCRYPTION
AS
BEGIN
    DECLARE @Config XML = CONVERT(XML, CONVERT(nvarchar(max), @p1));
    EXEC dbo.sp_InsertarActualizarConfigCapturador_LlaveValorXML @XmlConfig = @Config;
END;
