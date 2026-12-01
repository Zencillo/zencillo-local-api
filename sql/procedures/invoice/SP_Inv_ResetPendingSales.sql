-- Regenerado tipado desde de329bd:app/modules/invoice/queries/reset_pending_sales.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ResetPendingSales
    @p1 VARCHAR(20) = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE C SET Estado = 0
    FROM dbo.CheckVentasEstacion AS C
    JOIN dbo.Venta AS V ON V.IdTurno = C.IdTurno AND V.CodigoVenta = C.IdVentaEstacion
    WHERE V.Estado = 'Finalizada' AND C.Estado IN (9,2);
END;
