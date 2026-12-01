-- Regenerado tipado desde de329bd:app/modules/invoice/queries/update_sale_check.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdateSaleCheck
    @p1 varchar(20) = NULL,
    @p2 int = NULL,
    @p3 VARCHAR(20) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE
        C
    SET
        Estado = @p1
    FROM
        dbo.CheckVentasEstacion AS C
    WHERE C.IdVentaEstacion = @p2;
END;
