-- Regenerado tipado desde de329bd:app/modules/license/queries/employee_login.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_EmployeeLogin
    @p1 varchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT Identificacion AS identificacion, Empleado, Capturador, JornadaZeta,
           Turno AS turno, Clave, Reimpresion AS reimpresion, Calibracion, ReporteX, Codigo
    FROM dbo.PermisosEmpleado
    WHERE Identificacion = @p1;
END;
