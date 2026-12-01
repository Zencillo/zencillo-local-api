-- Regenerado tipado desde de329bd:app/modules/license/queries/open_shift.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_OpenShift
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SELECT TOP 1
      1 AS Existe
    FROM TurnoEmpleado
    WHERE Isla = @p1
      AND Abierto = 1;
END;
