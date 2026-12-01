-- Generado desde app/modules/invoice/queries/preset_history_station.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_PresetHistoryStation
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT H.IdHistorialPreset, H.Cantidad, H.Hora, H.Cara, H.Tipo, H.IdTurno, H.Producto
    FROM dbo.HistorialPreset H
    WHERE (@p1 IS NULL OR H.IdTurno = @p2);
END;
