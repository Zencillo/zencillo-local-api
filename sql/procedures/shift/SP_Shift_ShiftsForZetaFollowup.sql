-- Regenerado tipado desde de329bd:app/modules/shift/queries/shifts_for_zeta_followup.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_ShiftsForZetaFollowup
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        IdTurno, FechaZeta, Isla, Fecha, HoraApertura, HoraCierre, Abierto,
        Identificacion, SincronizoApertura, SincronizoCierre, XMLApertura, XMLCierre,
        NumeroDeTurno, SincronizoLecturasIniciales, SincronizoLecturasFinales,
        ContrasenaEmpleado, Empleado
    FROM dbo.TurnoEmpleado WITH(NOLOCK)
    WHERE FechaZeta = @p1 AND Isla = @p2
    ORDER BY Isla, NumeroDeTurno DESC;
END;
