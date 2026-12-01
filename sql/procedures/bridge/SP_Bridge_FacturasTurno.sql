CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FacturasTurno
    @IdTipoDocumento int,
    @NMinutosMaximo int,
    @TopN int,
    @IdDocumento varchar(64) = NULL,
    @IdTurno int = NULL,
    @IdentificacionCliente varchar(64) = NULL,
    @TipoVentaExcluido varchar(32) = NULL,
    @CodigoIsla varchar(16) = NULL,
    @NumeroFactura varchar(64) = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT DISTINCT TOP (@TopN)
      FacturaCliente.IdFacturaCliente AS IdFacturaCliente,
      FacturaCliente.IdTipoDocumento AS IdTipoDocumento,
      FacturaCliente.IdDocumento AS IdDocumento,
      FacturaCliente.IdResolucion AS IdResolucion,
      FacturaCliente.IdFormaPago AS IdFormaPago,
      FacturaCliente.TipoFactura AS TipoFactura,
      ISNULL(FacturaCliente.NumeroFactura,'') AS NumeroFactura,
      ISNULL(FacturaCliente.PrefijoFactura,'') AS PrefijoFactura,
      FacturaCliente.Fecha AS Fecha,
      FacturaCliente.ValorTotalFactura AS ValorTotalFactura,
      FacturaCliente.Subtotal AS Subtotal,
      FacturaCliente.PorcentajeDescuento AS PorcentajeDescuento,
      FacturaCliente.ValorDescuento AS ValorDescuento,
      FacturaCliente.TotalIVAS AS TotalIVAS,
      FacturaCliente.IdTurno AS IdTurno,
      FacturaCliente.HoraEntrega AS HoraEntrega,
      FacturaCliente.CodigoElectronico AS CodigoElectronico,
      FacturaCliente.Propina AS Propina,
      FacturaCliente.TotalICE AS TotalICE,
      FacturaCliente.Placa AS Placa,
      FacturaCliente.IdentificacionCliente AS IdentificacionCliente,
      FacturaCliente.NombreCliente AS NombreCliente,
      FacturaCliente.TipoEmision AS TipoEmision,
      FacturaCliente.CodigoCara AS CodigoCara,
      FacturaCliente.PuntosAcumulados AS PuntosAcumulados,
      FacturaCliente.TotalaPagar AS TotalaPagar,
      FacturaCliente.SecuenciaVenta AS SecuenciaVenta,
      FacturaCliente.Facturada AS Facturada,
      FacturaCliente.Fidelizada AS Fidelizada,
      FacturaCliente.FormasPago AS FormasPago,
      FacturaCliente.TipoVenta AS TipoVenta,
      FacturaCliente.CodigoIsla AS CodigoIsla,
      FacturaCliente.DatosImpresionFactura AS DatosImpresionFactura,
      FacturaCliente.FechaProximaRevicion,
      FacturaCliente.Kilometraje,
      FacturaCliente.IdentificacionConductor,
      FacturaCliente.NombreConductor,
      FacturaCliente.VentaConvertida,
      FacturaCliente.IdVentaEstacion,
      Venta.ValorAutorizado AS ValorAutorizado,
      (Venta.ValorAutorizado - Venta.ValorVenta) AS Cambio,
      ISNULL(Venta.VolumenVenta,0) AS Volumen,
      ISNULL(FacturaCliente.Anulada,0) AS Anulada,
      ISNULL(FacturaCliente.panterapago,0) AS panterapago,
      FacturaClienteFidelizada.Mensaje AS MensajeFidelizacion,
      FacturaClienteFidelizada.Estado AS FidelizacionActiva,
      FormaPagoVenta.XMLConsolidador,
      ClienteOffLine.Correo AS CorreoCliente
    FROM dbo.FacturaCliente WITH(NOLOCK)
    LEFT JOIN dbo.Venta WITH(NOLOCK)
      ON FacturaCliente.IdVentaEstacion = Venta.CodigoVenta
     AND FacturaCliente.TipoVenta IN (1, 2)
    LEFT JOIN dbo.FacturaClienteFidelizada WITH(NOLOCK)
      ON FacturaCliente.IdFacturaCliente = FacturaClienteFidelizada.IdFacturaCliente
    LEFT JOIN dbo.FormaPagoVenta WITH(NOLOCK)
      ON FormaPagoVenta.IdDocumento = FacturaCliente.IdDocumento
     AND FormaPagoVenta.IdTurno = FacturaCliente.IdTurno
    LEFT JOIN dbo.ClienteOffLine WITH(NOLOCK)
      ON ClienteOffLine.Identificacion = FacturaCliente.IdentificacionCliente
    WHERE FacturaCliente.IdTipoDocumento = @IdTipoDocumento
      AND ((@NMinutosMaximo = 0) OR (FacturaCliente.Fecha > DATEADD(MINUTE, -@NMinutosMaximo, GETDATE())))
      AND (@IdDocumento IS NULL OR @IdDocumento = '' OR FacturaCliente.IdDocumento LIKE @IdDocumento)
      AND (@IdTurno IS NULL OR FacturaCliente.IdTurno = @IdTurno)
      AND (@IdentificacionCliente IS NULL OR @IdentificacionCliente = '' OR FacturaCliente.IdentificacionCliente = @IdentificacionCliente)
      AND (@TipoVentaExcluido IS NULL OR @TipoVentaExcluido = '' OR FacturaCliente.TipoVenta <> @TipoVentaExcluido)
      AND (@CodigoIsla IS NULL OR @CodigoIsla = '' OR FacturaCliente.CodigoIsla = @CodigoIsla)
      AND (@NumeroFactura IS NULL OR @NumeroFactura = '' OR ISNULL(FacturaCliente.NumeroFactura,'') = @NumeroFactura)
    ORDER BY FacturaCliente.Fecha DESC;
END;
