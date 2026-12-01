-- Regenerado tipado desde de329bd:app/modules/shift/queries/final_nozzle.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_FinalNozzle
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 decimal(18,3) = NULL,
    @p6 decimal(18,7) = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.sp_GuardarTurnoDetalleLecturaFinal @IdTurno = @p3, @CodigoManguera = @p4, @Lectura = @p5, @Precio = @p6;
END;
