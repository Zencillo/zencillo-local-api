-- Generado desde app/modules/shift/queries/open_shifts.sql
-- DEMO: compatibility_level 100 — sin STRING_SPLIT; filtro CSV con LIKE.
CREATE OR ALTER PROCEDURE dbo.SP_Shift_OpenShifts
    @IslasCsv nvarchar(max)
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        [IdTurno], [FechaZeta], [Isla], [Fecha], [HoraApertura], [HoraCierre],
        [Abierto], [TurnoEmpleado].[Identificacion], [SincronizoApertura],
        [SincronizoCierre], [XMLApertura], [XMLCierre], [NumeroDeTurno],
        [SincronizoLecturasIniciales], [SincronizoLecturasFinales],
        [SincronizoTotalOperaciones], [TurnoEmpleado].[Empleado],
        [ContrasenaEmpleado], [FechaCierre],
        ISNULL(PE.Codigo, '') AS CodigoEmpleado
    FROM [dbo].[TurnoEmpleado] WITH(NOLOCK)
    LEFT JOIN PermisosEmpleado AS PE WITH(NOLOCK)
        ON PE.Identificacion = TurnoEmpleado.Identificacion
    WHERE Abierto = 1
      AND (N',' + @IslasCsv + N',') LIKE (N'%,' + CAST(Isla AS nvarchar(20)) + N',%');
END;
