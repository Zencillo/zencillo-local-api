-- Inline migrado desde license/operations.py authenticate_cloud_license
CREATE OR ALTER PROCEDURE dbo.SP_Lic_AuthenticateCloud
    @IdCompania int,
    @UsuarioLicencia varchar(50)
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IdCompania, IdCentroVenta, CodigoIsla, UsuarioLicencia, ContrasenaLicencia
    FROM dbo.ConfiguracionInicial
    WHERE IdCompania = @IdCompania AND UsuarioLicencia = @UsuarioLicencia;
END;
