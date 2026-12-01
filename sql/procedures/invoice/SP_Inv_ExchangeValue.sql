-- Regenerado tipado desde de329bd:app/modules/invoice/queries/exchange_value.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ExchangeValue
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.sp_ValorCanjeUltimaVenta @CodigoCara = @p5;
END;
