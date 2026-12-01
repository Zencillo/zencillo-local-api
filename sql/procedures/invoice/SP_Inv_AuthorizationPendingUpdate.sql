-- Regenerado tipado desde de329bd:app/modules/invoice/queries/authorization_pending_update.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_AuthorizationPendingUpdate
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE AP SET pendiente = 0, fechaprocesado = GETDATE()
    FROM dbo.autorizacion_pendiente AP
    WHERE AP.idautorizacionpendiente = @p1;
END;
