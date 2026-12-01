-- Regenerado tipado desde de329bd:app/modules/shift/queries/preset_history.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_PresetHistory
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IdHistorialPreset, Cantidad, Hora, Cara, Tipo, IdTurno, Producto
    FROM dbo.HistorialPreset WHERE IdTurno = @p1;
END;
