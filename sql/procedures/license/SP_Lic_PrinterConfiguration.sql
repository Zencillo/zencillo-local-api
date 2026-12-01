-- Regenerado tipado desde de329bd:app/modules/license/queries/printer_configuration.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_PrinterConfiguration
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
          Isla,
          IpImpresora,
          Puerto,
          NombreImpresora
        FROM ConfiguracionImpresoraIsla;
END;
