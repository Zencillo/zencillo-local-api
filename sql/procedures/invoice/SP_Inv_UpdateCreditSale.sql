-- Regenerado tipado desde de329bd:app/modules/invoice/queries/update_credit_sale.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdateCreditSale
    @p1 varchar(20) = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.VentasCupo SET Estado = @p1
    WHERE IdVentaEstacion = @p2;
END;
