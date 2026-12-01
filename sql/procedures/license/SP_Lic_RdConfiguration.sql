-- Regenerado tipado desde de329bd:app/modules/license/queries/rd_configuration.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_RdConfiguration
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
          IdConfiguracionRD,
          IdConfiguracionPOS,
          CodigoComprobanteFacAutomatica,
          VentaTodosLosPos
        FROM ConfiguracionRD;
END;
