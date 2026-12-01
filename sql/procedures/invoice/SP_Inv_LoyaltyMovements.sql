-- Regenerado tipado desde de329bd:app/modules/invoice/queries/loyalty_movements.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_LoyaltyMovements
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 VARCHAR(20) = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
      FCF.IdFacturaCliente,
      FCF.Acumulado,
      FCF.Redimido,
      FCF.BalanceActual,
      FCF.PuntosActivos,
      FCF.IdentificacionFidelizado,
      FCF.NombreFidelizado,
      FCF.Mensaje,
      FCF.Fecha,
      FCF.ValorRedimido,
      FCF.IdTransaccion,
      FCF.Estado,
      FCF.ValorAcumulado,
      FCF.idtipoidentificacion,
      FCF.TipoPrograma,
      FCF.IdTipoIdentificacionPromocion,
      FCF.NombreClientePromocion,
      FCF.IdentificacionPromocion,
      FCF.IdTipoVehiculo,
      ISNULL(FC.PrefijoFactura, '') AS PrefijoFactura,
      ISNULL(FC.NumeroFactura, '') AS NumeroFactura
    FROM FacturaClienteFidelizada FCF WITH(NOLOCK)
    INNER JOIN FacturaCliente FC WITH(NOLOCK)
      ON FC.IdFacturaCliente = FCF.IdFacturaCliente
    WHERE FCF.TipoPrograma = @p1
      AND FC.IdTurno = @p2
    ORDER BY FCF.Fecha DESC;
END;
