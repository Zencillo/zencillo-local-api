-- Regenerado tipado desde de329bd:app/modules/license/queries/cloud_license.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_CloudLicense
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT UsuarioLicencia, ContrasenaLicencia
    FROM dbo.ConfiguracionInicial
    WHERE IdCompania = @p1 AND IdCentroVenta = @p2 AND CodigoIsla = @p3;
END;
