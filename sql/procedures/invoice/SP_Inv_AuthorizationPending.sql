-- Regenerado tipado desde de329bd:app/modules/invoice/queries/authorization_pending.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_AuthorizationPending
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT AP.idautorizacionpendiente, AP.identificacioncliente, AP.nombrecliente,
      AP.valorautorizado, AP.tipopreset, AP.formapago, AP.producto, AP.cupoexterno,
      AP.placa, AP.rom, AP.idtransaccion, AP.generanotaentrega, AP.cara, AP.fecha,
      AP.fechaprocesado, AP.pendiente
    FROM dbo.autorizacion_pendiente AP WITH (NOLOCK)
    WHERE AP.Isla = @p1 AND AP.pendiente = 1
      AND AP.fecha >= DATEADD(SECOND, -35, GETDATE())
    ORDER BY AP.idautorizacionpendiente DESC;
END;
