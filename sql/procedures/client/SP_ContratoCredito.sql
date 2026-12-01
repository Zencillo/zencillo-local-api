-- Tipos DEMO: contrato_credito.identificacion varchar(50)
CREATE OR ALTER PROCEDURE dbo.SP_ContratoCredito
    @Identificacion varchar(100)
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TOP 1
      [idcontratocredito],
      [idcliente],
      [identificacion],
      [cliente],
      [fechainicio],
      [fechafin],
      [descripcion],
      [numero]
    FROM [dbo].[contrato_credito] WITH (NOLOCK)
    WHERE REPLACE(REPLACE(REPLACE(LTRIM(RTRIM([identificacion])), '-', ''), ' ', ''), '.', '') = @Identificacion;
END;
