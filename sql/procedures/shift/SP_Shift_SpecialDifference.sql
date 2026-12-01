-- Regenerado tipado desde de329bd:app/modules/shift/queries/special_difference.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_SpecialDifference
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT SUM(ISNULL(fcd.Subtotal - (fcd.Cantidad * lec.Precio),0)) AS total
        FROM FacturaCliente as fc with(nolock)
        INNER JOIN MangueraTanque AS Man on Man.CodigoManguera=fc.CodigoManguera
        INNER JOIN TurnoDetalle lec with(nolock) ON Man.IdManguera = lec.IdManguera and lec.IdTurno=fc.IdTurno
        INNER JOIN FacturaClienteDetalle AS fcd on fc.IdFacturaCliente = fcd.IdFacturaCliente
        WHERE fc.IdTurno = @p1 AND ISNULL(fc.precio_especial, 0) = 1;
END;
