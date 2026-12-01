-- Regenerado tipado desde de329bd:app/modules/shift/queries/inventory_balances.sql
CREATE OR ALTER PROCEDURE dbo.SP_Shift_InventoryBalances
    @p1 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT art.CodigoArticulo, art.Articulo, art.NombreCorto, art_inv.saldo
    FROM articuloexistencia_pv AS art_inv
    INNER JOIN Articulo AS art ON art.IdArticulo = art_inv.idarticulo
    WHERE art_inv.idpuntoventa = @p1 AND art.Estado = 1 AND art.Combustible = 0;
END;
