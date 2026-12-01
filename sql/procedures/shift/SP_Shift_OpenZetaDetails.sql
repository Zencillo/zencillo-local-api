-- Regenerado tipado desde de329bd:app/modules/shift/queries/open_zeta_details.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_OpenZetaDetails
    @p1 int = NULL,
    @p2 int = NULL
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
            FROM [dbo].[JornadaZeta] WITH(NOLOCK)
            WHERE Abierta = 1 AND (CAST(@p1 AS int) IS NULL OR Fecha = @p2)
            ORDER BY JornadaZeta.Fecha DESC;
END;
