-- Regenerado tipado desde de329bd:app/modules/license/queries/update_initial_environment.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_UpdateInitialEnvironment
    @p1 varchar(5) = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.ConfiguracionInicial SET TipoAmbiente = @p1 WHERE CodigoIsla = @p2;
END;
