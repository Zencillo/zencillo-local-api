-- Regenerado tipado desde de329bd:app/modules/invoice/queries/sales_by_codes.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_SalesByCodes
    @p1 nvarchar(max) = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Ids XML = CONVERT(XML, CONVERT(nvarchar(max), @p1));
    SELECT TOP (1000) 
          [IdVenta],
          [CodigoCara],
          [IdentificacionCliente],
          [Placa],
          [CodigoArticulo],
          [ValorAutorizado],
          [NombreCliente],
          [Credito],
          [Kilometraje],
          [Estado],
          [CodigoVenta],
          [ValorUnitario],
          [ValorVenta],
          [VolumenVenta],
          [CodigoPOS],
          [CodigoManguera],
          [CodigoIsla],
          [FactorPrecio],
          [CodigoCliente],
          [Calibracion],
          [Fecha],
          [FactorVenta],
          [FactorVolumen],
          [Prepago],
          [IdTurno],
          [IdSecuencial],
          [NumeroCapturador],
          [IdTranControladora],
          [TipoEmision],
          [TipoPreset],
          [FechaAutorizacion],
          [precio_especial]
        FROM Venta
        WHERE CodigoVenta IN (SELECT X.V.value('(text())[1]', 'int') FROM @Ids.nodes('/Ids/Id') AS X(V));
END;
