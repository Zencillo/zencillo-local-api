-- Regenerado tipado desde de329bd:app/modules/shift/queries/mark_invoicing.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_MarkInvoicing
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.TurnoEmpleado SET facturar_ventas = 1 WHERE IdTurno = @p1;
END;
