-- Regenerado tipado desde de329bd:app/modules/license/queries/refresh_payment.sql
CREATE OR ALTER PROCEDURE dbo.SP_Lic_RefreshPayment
    @p1 varchar(100) = NULL,
    @p2 varchar(10) = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE dbo.FormaPago SET FormaPagoFacturaElectronica = @p1 WHERE Codigo = @p2;
END;
