-- Tipado: @p1 cantidad = float (Python InventoryUpdate.cantidad: float / Capturador double).
-- No usar el tipo de columna saldo (int) como tipo de entrada: la resta original recibía double.
-- @p2/@p3 = idarticulo/idpuntoventa; @p4..@p7 = sentinels invoice_station() int.
CREATE OR ALTER PROCEDURE dbo.SP_Inv_UpdateInventory
    @p1 float = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL
WITH ENCRYPTION
AS
BEGIN
    UPDATE AEP SET saldo = ISNULL(AEP.saldo, 0) - @p1
    FROM dbo.articuloexistencia_pv AEP
    WHERE AEP.idarticulo = @p2 AND AEP.idpuntoventa = @p3;
END;
