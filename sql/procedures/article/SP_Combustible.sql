CREATE OR ALTER PROCEDURE dbo.SP_Combustible
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT [IdCombustible], [IdArticulo], [Color], [Nombre], [CodigoArticulo] FROM [Combustible];
END;
