-- Generado desde app/modules/invoice/queries/voided_payment_update.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_VoidedPaymentUpdate
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.FormaPagoDetalle SET Anulada = 1
    WHERE IdVenta = @p1;
END;
