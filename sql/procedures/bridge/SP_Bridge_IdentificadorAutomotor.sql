CREATE OR ALTER PROCEDURE dbo.SP_Bridge_IdentificadorAutomotor
    @IdCompania int,
    @Rom varchar(64)
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IA.ROM, AU.Placa, CC.CupoDisponible, CC.Identificacion,
           CC.NombreCliente, AU.Estado, AU.ConsumoDiario
    FROM dbo.IdentificadorAutomotor AS IA WITH(NOLOCK)
    INNER JOIN dbo.Automotor AS AU WITH(NOLOCK)
      ON IA.IdCompania = AU.IdCompania AND IA.IdAutomotor = AU.IdAutomotor
    INNER JOIN dbo.ClienteCupo AS CC WITH(NOLOCK)
      ON CC.IdCompania = AU.IdCompania AND CC.IdCliente = AU.IdCliente
    WHERE IA.IdCompania = @IdCompania AND IA.ROM = @Rom;
END;
