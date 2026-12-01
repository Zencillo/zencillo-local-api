CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FacturasConvertidas
    @IdTurno int = NULL,
    @IdFacturaCliente int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TOP 50
      FacturaCliente.IdFacturaCliente AS IdFacturaCliente,
      FacturaCliente.IdTipoDocumento AS IdTipoDocumento,
      FacturaClienteConversion.IdDocumento AS IdDocumento,
      FacturaClienteConversion.IdResolucion AS IdResolucion,
      FacturaCliente.IdFormaPago AS IdFormaPago,
      FacturaClienteConversion.TipoFactura AS TipoFactura,
      FacturaClienteConversion.NumeroFactura AS NumeroFactura,
      FacturaClienteConversion.PrefijoFactura AS PrefijoFactura,
      FacturaClienteConversion.Fecha AS Fecha,
      FacturaCliente.ValorTotalFactura AS ValorTotalFactura,
      FacturaCliente.Subtotal AS Subtotal,
      FacturaCliente.PorcentajeDescuento AS PorcentajeDescuento,
      FacturaCliente.ValorDescuento AS ValorDescuento,
      FacturaCliente.TotalIVAS AS TotalIVAS,
      FacturaCliente.IdTurno AS IdTurno,
      FacturaCliente.HoraEntrega AS HoraEntrega,
      FacturaClienteConversion.CodigoElectronico AS CodigoElectronico,
      FacturaCliente.Propina AS Propina,
      FacturaCliente.TotalICE AS TotalICE,
      FacturaClienteConversion.Placa AS Placa,
      FacturaClienteConversion.IdentificacionCliente AS IdentificacionCliente,
      FacturaClienteConversion.NombreCliente AS NombreCliente,
      FacturaCliente.TipoEmision AS TipoEmision,
      FacturaCliente.CodigoCara AS CodigoCara,
      FacturaCliente.PuntosAcumulados AS PuntosAcumulados,
      FacturaCliente.TotalaPagar AS TotalaPagar,
      FacturaClienteConversion.SecuenciaVenta AS SecuenciaVenta,
      FacturaCliente.Facturada AS Facturada,
      FacturaCliente.Fidelizada AS Fidelizada,
      FacturaCliente.FormasPago AS FormasPago,
      FacturaClienteConversion.TipoVenta AS TipoVenta,
      FacturaCliente.CodigoIsla AS CodigoIsla,
      FacturaCliente.DatosImpresionFactura AS DatosImpresionFactura,
      FacturaCliente.FechaProximaRevicion,
      FacturaClienteConversion.Kilometraje,
      FacturaCliente.IdentificacionConductor,
      FacturaCliente.NombreConductor,
      FacturaCliente.VentaConvertida
    FROM dbo.FacturaCliente WITH(NOLOCK)
    INNER JOIN dbo.FacturaClienteConversion WITH(NOLOCK)
      ON FacturaClienteConversion.IdFacturaCliente = FacturaCliente.IdFacturaCliente
    WHERE (@IdTurno IS NULL OR FacturaCliente.IdTurno = @IdTurno)
      AND (@IdFacturaCliente IS NULL OR FacturaCliente.IdFacturaCliente = @IdFacturaCliente)
    ORDER BY Fecha DESC;
END;
