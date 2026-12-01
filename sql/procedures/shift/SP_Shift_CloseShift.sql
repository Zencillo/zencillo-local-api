-- Regenerado tipado desde de329bd:app/modules/shift/queries/close_shift.sql
-- Tipos DEMO: HoraCierre/FechaCierre int; XMLCierre nvarchar(max); IdTurno/Isla int
CREATE OR ALTER PROCEDURE dbo.SP_Shift_CloseShift
    @p1 int = NULL,
    @p2 nvarchar(max) = NULL,
    @p3 nvarchar(max) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE TURNOEMPLEADO
        SET ABIERTO = 0,
            HORACIERRE = @p1,
            XMLCierre = CASE WHEN @p2 IS NULL THEN XMLCierre ELSE @p3 END,
            FECHACIERRE = @p4
        WHERE IDTURNO = @p5;
END;
