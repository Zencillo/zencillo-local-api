-- Regenerado tipado desde de329bd:app/modules/invoice/queries/payment_details.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_PaymentDetails
    @p1 XML = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 int = NULL,
    @p9 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Ids XML = @p1;
    SELECT FPD.*, FC.IdFacturaCliente, FC.IdDocumento, FC.IdTurno AS IdTurno_Fa,
      FC.IdTipoDocumento, FC.CodigoIsla, FC.Fecha, FC.HoraEntrega,
      FC.IdentificacionCliente, FC.NombreCliente, FC.IdResolucion,
      FC.PrefijoFactura, FC.NumeroFactura, FC.IdFormaPago AS IdFormaPago_Fa,
      FC.FormasPago, FC.Placa, FC.Kilometraje, FC.TotalIVAS, FC.Subtotal,
      FC.ValorTotalFactura, FC.PorcentajeDescuento, FC.ValorDescuento,
      FC.Propina, FC.TotalICE, FC.ValorTotalSinSubsidioECU, FC.AhorroPorSubsidioECU,
      FC.RecaudoSUIC, FC.TotalaPagar, FC.CodigoElectronico, FC.CodigoCara,
      FC.CodigoManguera, FC.IdVentaEstacion, FC.SecuenciaVenta, FC.PuntosAcumulados,
      FC.FechaProximaRevicion, FC.TipoVenta AS TipoVenta_Fa, FC.TipoFactura,
      FC.TipoEmision, FC.Facturada, FC.Fidelizada, FC.Impresa,
      FC.DatosImpresionFactura, FC.IdentificacionConductor, FC.NombreConductor,
      FC.IdentPasaporte, FC.TotalFleet
    FROM dbo.FormaPagoDetalle FPD WITH (NOLOCK)
    INNER JOIN dbo.FacturaCliente FC WITH (NOLOCK)
      ON FC.IdDocumento = FPD.IdVenta AND FC.IdTurno = FPD.IdTurno
    WHERE (@p2 IS NULL OR FPD.IdVenta = @p3) AND (@p4 IS NULL OR FPD.IdTurno = @p5)
      AND (@Ids IS NULL OR FPD.IdVenta IN (
        SELECT N.value('.', 'INT') FROM @Ids.nodes('/Ids/Id') T(N)))
    ORDER BY FPD.IdVenta DESC;
END;
