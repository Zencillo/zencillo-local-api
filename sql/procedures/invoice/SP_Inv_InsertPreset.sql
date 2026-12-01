-- Regenerado tipado desde de329bd:app/modules/invoice/queries/insert_preset.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_InsertPreset
    @p1 decimal(18,7) = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 bit = NULL,
    @p5 varchar(50) = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 int = NULL,
    @p9 int = NULL,
    @p10 int = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT dbo.HistorialPreset (Cantidad, Hora, Cara, Tipo, IdTurno, Producto)
    VALUES (@p1, @p2, @p3, @p4, @p6, @p5);
END;
