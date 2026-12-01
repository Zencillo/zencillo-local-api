-- Regenerado tipado desde de329bd:app/modules/invoice/queries/update_credit_sale_delivery.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdateCreditSaleDelivery
    @p1 varchar(20) = NULL,
    @p2 varchar(10) = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.VentasCupo SET Estado = @p1, TipoEnvio = @p2
    WHERE IdVentaEstacion = @p3;
END;
