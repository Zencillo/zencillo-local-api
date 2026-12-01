CREATE OR ALTER PROCEDURE dbo.SP_ConfiguracionRedondeo
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT [Documento], [Posicion], [Descripcion], [AplicaRedondeo], [FactorRedondeo]
    FROM [ConfiguracionRedondeo];
END;
