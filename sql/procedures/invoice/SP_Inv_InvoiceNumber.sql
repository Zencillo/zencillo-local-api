-- Regenerado tipado desde de329bd:app/modules/invoice/queries/invoice_number.sql
CREATE OR ALTER PROCEDURE dbo.SP_Inv_InvoiceNumber
    @p1 int = NULL,
    @p2 int = NULL,
    @p3 int = NULL,
    @p4 int = NULL,
    @p5 varchar(max) = NULL,
    @p6 int = NULL,
    @p7 int = NULL,
    @p8 varchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    DECLARE @NumeroFacturaCompleto VARCHAR(MAX), @NuevoNumeroFactura INT,
            @IdResolucion INT, @PrefijoResolucion VARCHAR(MAX), @Resultado INT,
            @FechaExpiracionResolucion DATE, @ResultadoMensaje VARCHAR(MAX);
    EXEC dbo.spObtenerNumeroFactura
      @Isla = @p1, @IdCompania = @p2, @IdCentroVenta = @p3, @IdPuntoVenta = @p4,
      @CodComprobante = @p5, @CodArea = @p6, @nCanastilla = @p7, @pNumeroFactura = NULL,
      @pPrefijo = NULL, @pIdResolucion = 0, @pNoValidarResolucion = 0,
      @pActualizarResolution = @p8, @NumeroFacturaCompleto = @NumeroFacturaCompleto OUTPUT,
      @NuevoNumeroFactura = @NuevoNumeroFactura OUTPUT, @IdResolucion = @IdResolucion OUTPUT,
      @FechaExpiracionResolucion = @FechaExpiracionResolucion OUTPUT,
      @PrefijoResolucion = @PrefijoResolucion OUTPUT, @Resultado = @Resultado OUTPUT,
      @ResultadoMensaje = @ResultadoMensaje OUTPUT;
    SELECT @NumeroFacturaCompleto NumeroFacturaCompleto, @NuevoNumeroFactura NuevoNumeroFactura,
           @IdResolucion IdResolucion, @PrefijoResolucion PrefijoResolucion,
           @Resultado Resultado, @ResultadoMensaje ResultadoMensaje,
           @FechaExpiracionResolucion FechaExpiracionResolucion;
END;
