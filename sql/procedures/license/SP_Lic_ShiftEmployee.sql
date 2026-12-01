-- Regenerado tipado desde de329bd:app/modules/license/queries/shift_employee.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_ShiftEmployee
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 varchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT Identificacion, ContrasenaEmpleado AS ClaveTurno FROM dbo.TurnoEmpleado
    WHERE IdTurno = @p1 AND Isla = @p2 AND Abierto = 1 AND Identificacion = @p3;
END;
