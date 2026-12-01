-- Regenerado tipado desde de329bd:app/modules/shift/queries/initial_nozzle.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_InitialNozzle
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 decimal(18,2) = NULL,
    @p6 decimal(18,2) = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.sp_GuardarTurnoDetalleLecturaInicial @IdTurno = @p3, @CodigoManguera = @p4, @LecturaInicial = @p5, @Precio = @p6;
END;
