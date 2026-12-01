-- Regenerado tipado desde de329bd:app/modules/shift/queries/delete_presets.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_DeletePresets
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    DELETE FROM HistorialPreset WHERE HistorialPreset.IdTurno = @p1;
END;
