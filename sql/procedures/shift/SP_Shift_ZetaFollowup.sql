-- Regenerado tipado desde de329bd:app/modules/shift/queries/zeta_followup.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_ZetaFollowup
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT [IdJornadaZeta]
            ,[Fecha]
            ,[HoraApertura]
            ,[HoraCierre]
            ,[Abierta]
            ,[SincronizoApertura]
            ,[XMLLecturaInicialTanques]
            ,[XMLLecturaFinalTanques]
            ,[SincronizoCierre]
            ,[SincronizoLecturasIniciales]
            ,[SincronizoLecturasFinales]
            ,[SincronizoTotalOperaciones]
            ,[Empleado]
            ,[ContrasenaEmpleado]
            ,[ManejaConsola]
            ,[GuardaVariacion]
            ,[CodCapturadorApertura]
    FROM dbo.JornadaZeta WITH(NOLOCK)
    ORDER BY Fecha DESC;
END;
