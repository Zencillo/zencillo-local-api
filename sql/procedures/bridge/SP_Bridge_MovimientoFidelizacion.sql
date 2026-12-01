CREATE OR ALTER PROCEDURE dbo.SP_Bridge_MovimientoFidelizacion
    @IdDocumento int,
    @Acumulado decimal(18,6),
    @Redimido decimal(18,6),
    @BalanceActual decimal(18,6) = NULL,
    @PuntosActivos decimal(18,6) = NULL,
    @IdentificacionFidelizado nvarchar(50) = NULL,
    @NombreFidelizado nvarchar(200) = NULL,
    @Mensaje nvarchar(500) = NULL,
    @Fecha datetime = NULL,
    @ValorRedimido decimal(18,6) = NULL,
    @IdTransaccion varchar(50) = NULL,
    @Estado nvarchar(50) = NULL,
    @ValorAcumulado decimal(18,6) = NULL,
    @IdTipoIdentificacion int = NULL,
    @TipoPrograma int,
    @IdTipoIdentificacionPromocion nvarchar(50) = NULL,
    @NombreClientePromocion nvarchar(200) = NULL,
    @IdentificacionPromocion nvarchar(50) = NULL,
    @IdTipoVehiculo nvarchar(50) = NULL
WITH ENCRYPTION
AS
BEGIN
    IF EXISTS (
        SELECT 1 FROM dbo.FacturaClienteFidelizada
        WHERE IdFacturaCliente = @IdDocumento AND TipoPrograma = @TipoPrograma
    )
    BEGIN
        UPDATE dbo.FacturaClienteFidelizada
        SET Acumulado = @Acumulado,
            Redimido = @Redimido,
            BalanceActual = @BalanceActual,
            PuntosActivos = @PuntosActivos,
            IdentificacionFidelizado = @IdentificacionFidelizado,
            NombreFidelizado = @NombreFidelizado,
            Mensaje = @Mensaje,
            Fecha = @Fecha,
            ValorRedimido = @ValorRedimido,
            IdTransaccion = @IdTransaccion,
            Estado = @Estado,
            ValorAcumulado = @ValorAcumulado,
            IdTipoIdentificacion = @IdTipoIdentificacion,
            IdTipoIdentificacionPromocion = ISNULL(
                NULLIF(NULLIF(@IdTipoIdentificacionPromocion, '0'), ''),
                IdTipoIdentificacionPromocion
            ),
            NombreClientePromocion = @NombreClientePromocion,
            IdentificacionPromocion = ISNULL(NULLIF(@IdentificacionPromocion, ''), IdentificacionPromocion),
            IdTipoVehiculo = ISNULL(
                NULLIF(NULLIF(@IdTipoVehiculo, '0'), ''),
                IdTipoVehiculo
            )
        WHERE IdFacturaCliente = @IdDocumento AND TipoPrograma = @TipoPrograma;
    END
    ELSE
    BEGIN
        INSERT INTO dbo.FacturaClienteFidelizada
        (IdFacturaCliente, Acumulado, Redimido, BalanceActual, PuntosActivos,
         IdentificacionFidelizado, NombreFidelizado, Mensaje, Fecha, ValorRedimido,
         IdTransaccion, Estado, ValorAcumulado, IdTipoIdentificacion, TipoPrograma,
         IdTipoIdentificacionPromocion, NombreClientePromocion,
         IdentificacionPromocion, IdTipoVehiculo)
        VALUES
        (@IdDocumento, @Acumulado, @Redimido, @BalanceActual, @PuntosActivos,
         @IdentificacionFidelizado, @NombreFidelizado, @Mensaje, @Fecha, @ValorRedimido,
         @IdTransaccion, @Estado, @ValorAcumulado, @IdTipoIdentificacion, @TipoPrograma,
         @IdTipoIdentificacionPromocion, @NombreClientePromocion,
         @IdentificacionPromocion, @IdTipoVehiculo);
    END
END;
