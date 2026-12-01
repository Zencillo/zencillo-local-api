-- Regenerado tipado desde de329bd:app/modules/invoice/queries/void_invoice.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_VoidInvoice
    @p1 bit = NULL,
    @p2 int = NULL,
    @p3 VARCHAR(20) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.FacturaCliente SET anulada = @p1
    WHERE IdFacturaCliente = @p2;
END;
