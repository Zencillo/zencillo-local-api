-- Regenerado tipado desde de329bd:app/modules/shift/queries/insert_shift_expense.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_InsertShiftExpense
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 decimal(17,7) = NULL,
    @p5 varchar(2000) = NULL,
    @p6 varchar(20) = NULL,
    @p7 bit = NULL,
    @p8 int = NULL,
    @p9 int = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.gasto_turno (idcompania, idturno, idgastotipo, valor, descripcion, numerofactura, sincronizado)
    SELECT @p1, @p2, @p3, @p4, @p5, @p6, @p7
    WHERE EXISTS (SELECT 1 FROM dbo.TurnoEmpleado WHERE IdTurno = @p8 AND Isla = @p9);
END;
