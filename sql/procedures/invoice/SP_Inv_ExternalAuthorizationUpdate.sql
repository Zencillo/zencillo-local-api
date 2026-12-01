-- Regenerado tipado desde de329bd:app/modules/invoice/queries/external_authorization_update.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ExternalAuthorizationUpdate
    @p1 int = NULL,
    @p2 varchar(max) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE AE SET Process = @p1, FechaEjecucion = SYSDATETIME(), Mensaje = @p2, Autorizado = @p3
    FROM dbo.AutorizacionExterna AE
    WHERE AE.IdAutorizacion = @p4;
END;
