-- Regenerado tipado desde de329bd:app/modules/invoice/queries/deliveries_by_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_DeliveriesByShift
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT A.IdActaEntrega, A.NumeroActaEntrega, A.Identificacion, A.NombreCliente, A.TotalRedimido, A.Fecha, A.IdTurno
    FROM dbo.ActaEntrega AS A WHERE A.IdTurno = @p1;
END;
