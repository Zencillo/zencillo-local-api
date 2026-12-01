-- Regenerado tipado desde de329bd:app/modules/shift/queries/open_shift_for_zeta.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_OpenShiftForZeta
    @p1 int = NULL,
    @p2 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT 
        TurnoEmpleado.IdTurno AS IdTurno,        
        TurnoEmpleado.FechaZeta AS FechaZeta,        
        TurnoEmpleado.Isla AS Isla,        
        TurnoEmpleado.Fecha AS Fecha,        
        TurnoEmpleado.HoraApertura AS HoraApertura,        
        TurnoEmpleado.HoraCierre AS HoraCierre,        
        TurnoEmpleado.Abierto AS Abierto,        
        TurnoEmpleado.Identificacion AS Identificacion,        
        TurnoEmpleado.SincronizoApertura AS SincronizoApertura,        
        TurnoEmpleado.SincronizoCierre AS SincronizoCierre,        
        TurnoEmpleado.XMLApertura AS XMLApertura,        
        TurnoEmpleado.XMLCierre AS XMLCierre,        
        TurnoEmpleado.NumeroDeTurno AS NumeroDeTurno,        
        TurnoEmpleado.SincronizoLecturasIniciales AS SincronizoLecturasIniciales,        
        TurnoEmpleado.SincronizoLecturasFinales AS SincronizoLecturasFinales,        
        TurnoEmpleado.ContrasenaEmpleado AS ContrasenaEmpleado,
        TurnoEmpleado.Empleado AS Empleado
    FROM 
        TurnoEmpleado WITH(NOLOCK)
    WHERE 
        TurnoEmpleado.FechaZeta = @p1
        AND TurnoEmpleado.Isla = @p2
        AND TurnoEmpleado.Abierto =1;
END;
