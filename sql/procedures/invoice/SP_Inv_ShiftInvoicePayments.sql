-- Regenerado tipado desde de329bd:app/modules/invoice/queries/shift_invoice_payments.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_ShiftInvoicePayments
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TOP (CAST(@p1 AS int)) FC.IdFacturaCliente, FC.CodigoCara, FC.FormasPago, FC.IdDocumento,
      FC.ValorTotalFactura - ISNULL(FC.ValorDescuento, 0) AS ValorTotalFactura,
      ISNULL(FC.NumeroFactura, '') AS NumeroFactura, CPV.IdVenta,
      CPV.CambioFormaPagoVenta, FC.TipoVenta, FC.IdFormaPago,
      ISNULL(FC.PrefijoFactura, '') AS PrefijoFactura,
      ISNULL(FC.IdentificacionCliente, '') AS IdentificacionCliente,
      ISNULL(FC.Fidelizada, 0) AS Fidelizada
    FROM dbo.ControlProcesosPorVenta CPV WITH (NOLOCK)
    INNER JOIN dbo.FacturaCliente FC WITH (NOLOCK)
      ON CPV.IdVenta = FC.IdDocumento AND CPV.IdTurno = FC.IdTurno
    WHERE FC.IdTurno = @p2 AND CPV.CambioFormaPagoVenta = 0 AND CPV.TipoVenta <> 2
      AND FC.IdFormaPago <> 6 AND ISNULL(FC.Anulada, 0) <> 1
      AND ISNULL(FC.panterapago, 0) = 0
    ORDER BY CPV.IdVenta DESC;
END;
