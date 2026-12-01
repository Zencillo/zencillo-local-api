CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FormaPagoDetalleVenta
    @IdVenta int,
    @IdTurno int,
    @IdVentaAdicional int,
    @Valor float
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.FormaPagoDetalleVenta (IdVenta, IdTurno, IdVentaAdicional, Valor)
    VALUES (@IdVenta, @IdTurno, @IdVentaAdicional, @Valor);
END;
