-- Regenerado tipado desde de329bd:app/modules/invoice/queries/complete_invoice.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_CompleteInvoice
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 int = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 nvarchar(max) = NULL,
    @p9 nvarchar(100) = NULL,
    @p10 int = NULL,
    @p11 nvarchar(50) = NULL,
    @p12 nvarchar(20) = NULL,
    @p13 nvarchar(20) = NULL,
    @p14 nvarchar(50) = NULL,
    @p15 bit = NULL,
    @p16 bit = NULL,
    @p17 bit = NULL,
    @p18 bit = NULL
WITH ENCRYPTION
AS
BEGIN
    EXEC dbo.SP_GET_FACTURAS_CLIENTE_COMPLETE
        @MinutosAntes = @p4, @IdTipoDocumento = @p5, @TopN = @p6, @IdFacturaCliente = @p7,
        @IdsFacturaCliente = @p8, @IdDocumento = @p9, @IdTurno = @p10, @IdentificacionCliente = @p11,
        @TipoVentaExcluido = @p12, @CodigoIsla = @p13, @NumeroFactura = @p14, @SoloConvertidos = @p15,
        @FromFormaPago = @p16, @NotaCredito = @p17, @IsIdDocumento = @p18;
END;
