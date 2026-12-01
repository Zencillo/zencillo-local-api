-- Regenerado tipado desde de329bd:app/modules/shift/queries/island_has_open_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_IslandHasOpenShift
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT CAST(CASE WHEN EXISTS (
        SELECT 1 FROM dbo.TurnoEmpleado WITH(NOLOCK)
        WHERE Isla = @p1 AND Abierto = 1
    ) THEN 1 ELSE 0 END AS INT) AS Abierto;
END;
