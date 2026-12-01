-- Regenerado tipado desde de329bd:app/modules/license/queries/startup_shift_identity.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_StartupShiftIdentity
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TE.IdTurno, TE.Identificacion, TE.Empleado AS EmpleadoTurno,
           ISNULL(PE.Codigo, '') AS CodigoEmpleado, JZ.Empleado AS EmpleadoJornadaZeta, CONVERT(NVARCHAR(MAX), TE.XMLApertura) AS XMLApertura
    FROM dbo.TurnoEmpleado AS TE
    LEFT JOIN dbo.PermisosEmpleado AS PE ON PE.Identificacion = TE.Identificacion
    LEFT JOIN dbo.JornadaZeta AS JZ ON JZ.Fecha = TE.FechaZeta AND JZ.Abierta = 1
    WHERE TE.Isla = @p1 AND TE.Abierto = 1 AND EXISTS (
        SELECT 1 FROM dbo.ConfiguracionInicial AS CI
        WHERE CI.CodigoIsla = TE.Isla AND CI.IdCompania = @p2 AND CI.IdCentroVenta = @p3
    );
END;
