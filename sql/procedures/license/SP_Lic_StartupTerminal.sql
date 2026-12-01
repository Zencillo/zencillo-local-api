-- Regenerado tipado desde de329bd:app/modules/license/queries/startup_terminal.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_StartupTerminal
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT P.IdConfiguracion, P.MID, P.TID, P.TIC FROM dbo.ConfiguracionPOS AS P
    WHERE P.IdCompania = @p1 AND P.CodigoIsla = @p2 AND EXISTS (
        SELECT 1 FROM dbo.ConfiguracionInicial AS CI
        WHERE CI.IdCompania = P.IdCompania AND CI.CodigoIsla = P.CodigoIsla AND CI.IdCentroVenta = @p3
    );
END;
