-- Regenerado tipado desde de329bd:app/modules/shift/queries/special_sale.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_SpecialSale
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
            ISNULL(SUM(FC.Subtotal), 0) AS VentaEspecial
        FROM FacturaCliente AS FC
        WHERE FC.IdTurno = @p1
          AND ISNULL(FC.precio_especial, 0) = 1
          AND FC.TipoVenta = 1;
END;
