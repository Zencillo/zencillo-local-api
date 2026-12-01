-- Regenerado tipado desde de329bd:app/modules/shift/queries/delete_all_presets.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_DeleteAllPresets
WITH ENCRYPTION
AS
BEGIN
    DELETE FROM HistorialPreset;
END;
