-- Regenerado tipado desde de329bd:app/modules/invoice/queries/update_printer_width.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdatePrinterWidth
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.ConfiguracionInicial SET ImpresoraCaracteresNumero = @p1
    WHERE CodigoIsla = @p2;
END;
