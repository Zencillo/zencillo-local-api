-- Regenerado tipado desde de329bd:app/modules/shift/queries/shift_expenses.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_ShiftExpenses
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT gtp.gastotipo AS gasto, SUM(gt.valor) AS total
    FROM gasto_turno gt
    INNER JOIN gasto_tipo gtp ON gtp.idgastotipo = gt.idgastotipo
    WHERE gt.idturno = @p1
    GROUP BY gtp.gastotipo;
END;
