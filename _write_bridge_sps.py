from pathlib import Path

root = Path(__file__).resolve().parent / "sql" / "procedures" / "bridge"
root.mkdir(parents=True, exist_ok=True)

files = {
    "SP_Bridge_IdentificadorAutomotor.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_IdentificadorAutomotor
    @IdCompania int,
    @Rom nvarchar(64)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT IA.ROM, AU.Placa, CC.CupoDisponible, CC.Identificacion,
           CC.NombreCliente, AU.Estado, AU.ConsumoDiario
    FROM dbo.IdentificadorAutomotor AS IA WITH(NOLOCK)
    INNER JOIN dbo.Automotor AS AU WITH(NOLOCK)
    ON IA.IdCompania = AU.IdCompania AND IA.IdAutomotor = AU.IdAutomotor
    INNER JOIN dbo.ClienteCupo AS CC WITH(NOLOCK)
    ON CC.IdCompania = AU.IdCompania AND CC.IdCliente = AU.IdCliente
    WHERE IA.IdCompania = @IdCompania AND IA.ROM = @Rom;
END;
""",
    "SP_Bridge_TurnoResumen.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_TurnoResumen
    @IdTurno int
AS
BEGIN
    SET NOCOUNT ON;
    SELECT
        (SELECT ISNULL(SUM(Valor), 0) FROM dbo.AcumuladoraFormaPago WITH(NOLOCK)
         WHERE IdTurno = @IdTurno AND Codigo = 4) AS TotalEfectivo,
        (SELECT ISNULL(SUM(ValorBillete), 0) + ISNULL(SUM(ValorMoneda), 0)
         FROM dbo.BolsasTurno WITH(NOLOCK) WHERE IdTurno = @IdTurno) AS TotalConsignacion,
        (SELECT ISNULL(SUM(AcmCashBackTurno.Total), 0) FROM dbo.FormaPago
         INNER JOIN dbo.AcmCashBackTurno ON FormaPago.Codigo = AcmCashBackTurno.CodigoFP
         WHERE AcmCashBackTurno.IdTurno = @IdTurno) AS TotalCashback,
        (SELECT ISNULL(SUM(gasto_turno.valor), 0) FROM dbo.gasto_turno
         WHERE gasto_turno.IdTurno = @IdTurno) AS TotalGasto,
        (SELECT ISNULL((SELECT TOP 1 CAST(CodigoBolsa AS INT) + 1
         FROM dbo.BolsasTurno WITH(NOLOCK) WHERE IdTurno = @IdTurno
         ORDER BY CAST(CodigoBolsa AS INT) DESC), 1)) AS SiguienteCodigoBolsa;
END;
""",
    "SP_Bridge_GastoTurnoDetalle.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_GastoTurnoDetalle
AS
BEGIN
    SET NOCOUNT ON;
    SELECT idgastoturno, gasto_tipo.gastotipo AS gasto,
           gasto_turno.idcompania, idturno, gasto_turno.idgastotipo,
           valor, descripcion, numerofactura, sincronizado
    FROM dbo.gasto_turno
    INNER JOIN dbo.gasto_tipo
    ON gasto_tipo.idgastotipo = gasto_turno.idgastotipo;
END;
""",
    "SP_Bridge_AuditoriaContingencia.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_AuditoriaContingencia
    @Operacion nvarchar(20),
    @Fecha nvarchar(32) = NULL,
    @Proceso nvarchar(128) = NULL,
    @Usuario nvarchar(128) = NULL,
    @Descripcion nvarchar(1024) = NULL
AS
BEGIN
    IF @Operacion = N'LIST'
    BEGIN
        SET NOCOUNT ON;
        SELECT id, fecha, proceso, usuario, descripcion
        FROM dbo.AuditoriaContingencia WITH(NOLOCK);
        RETURN;
    END;

    IF @Operacion = N'INSERT'
    BEGIN
        INSERT INTO dbo.AuditoriaContingencia
            (Fecha, Proceso, Usuario, Descripcion)
        VALUES (@Fecha, @Proceso, @Usuario, @Descripcion);
        RETURN;
    END;

    RAISERROR(N'SP_Bridge_AuditoriaContingencia: operacion no soportada.', 16, 1);
END;
""",
    "SP_Bridge_BolsaTurno.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_BolsaTurno
    @IdTurno int,
    @CodigoBolsa nvarchar(32),
    @ValorBillete float,
    @ValorMoneda float,
    @FechaZeta nvarchar(32),
    @HoraTurno nvarchar(32),
    @Sincronizo int,
    @Nota nvarchar(512)
AS
BEGIN
    INSERT INTO dbo.BolsasTurno
        (IdTurno, CodigoBolsa, ValorBillete, ValorMoneda, FechaZeta,
         HoraTurno, Sincronizo, Nota)
    VALUES (@IdTurno, @CodigoBolsa, @ValorBillete, @ValorMoneda, @FechaZeta,
            @HoraTurno, @Sincronizo, @Nota);
END;
""",
    "SP_Bridge_FormaPagoDetalleVenta.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FormaPagoDetalleVenta
    @IdVenta int,
    @IdTurno int,
    @IdVentaAdicional int,
    @Valor float
AS
BEGIN
    INSERT INTO dbo.FormaPagoDetalleVenta
        (IdVenta, IdTurno, IdVentaAdicional, Valor)
    VALUES (@IdVenta, @IdTurno, @IdVentaAdicional, @Valor);
END;
""",
    "SP_Bridge_MovimientoFidelizacion.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_MovimientoFidelizacion
    @IdTurno sql_variant = NULL,
    @IdDocumento sql_variant = NULL,
    @Acumulado sql_variant = NULL,
    @Redimido sql_variant = NULL,
    @BalanceActual sql_variant = NULL,
    @PuntosActivos sql_variant = NULL,
    @IdentificacionFidelizado sql_variant = NULL,
    @NombreFidelizado sql_variant = NULL,
    @Mensaje sql_variant = NULL,
    @Fecha sql_variant = NULL,
    @ValorRedimido sql_variant = NULL,
    @IdTransaccion sql_variant = NULL,
    @Estado sql_variant = NULL,
    @ValorAcumulado sql_variant = NULL,
    @IdTipoIdentificacion sql_variant = NULL,
    @TipoPrograma sql_variant = NULL,
    @IdTipoIdentificacionPromocion sql_variant = NULL,
    @NombreClientePromocion sql_variant = NULL,
    @IdentificacionPromocion sql_variant = NULL,
    @IdTipoVehiculo sql_variant = NULL
AS
BEGIN
    INSERT INTO dbo.MovimientoFidelizacion
        (IdTurno, IdDocumento, Acumulado, Redimido, BalanceActual,
         PuntosActivos, IdentificacionFidelizado, NombreFidelizado,
         Mensaje, Fecha, ValorRedimido, IdTransaccion, Estado,
         ValorAcumulado, IdTipoIdentificacion, TipoPrograma,
         IdTipoIdentificacionPromocion, NombreClientePromocion,
         IdentificacionPromocion, IdTipoVehiculo)
    VALUES (@IdTurno, @IdDocumento, @Acumulado, @Redimido, @BalanceActual,
            @PuntosActivos, @IdentificacionFidelizado, @NombreFidelizado,
            @Mensaje, @Fecha, @ValorRedimido, @IdTransaccion, @Estado,
            @ValorAcumulado, @IdTipoIdentificacion, @TipoPrograma,
            @IdTipoIdentificacionPromocion, @NombreClientePromocion,
            @IdentificacionPromocion, @IdTipoVehiculo);
END;
""",
    "SP_Bridge_FacturasConvertidas.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FacturasConvertidas
    @IdTurno int = NULL,
    @IdFacturaCliente int = NULL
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
""",
    "SP_Bridge_FacturasTurno.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FacturasTurno
    @IdTipoDocumento int,
    @NMinutosMaximo int,
    @TopN int,
    @IdDocumento nvarchar(64) = NULL,
    @IdTurno int = NULL,
    @IdentificacionCliente nvarchar(64) = NULL,
    @TipoVentaExcluido nvarchar(32) = NULL,
    @CodigoIsla nvarchar(16) = NULL,
    @NumeroFactura nvarchar(64) = NULL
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
""",
    "SP_Bridge_ConfiguracionGeneral.sql": """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_ConfiguracionGeneral
    @Llave nvarchar(64),
    @Valor sql_variant
AS
BEGIN
    IF @Llave = N'ManejaZeta'
        UPDATE dbo.ConfiguracionGeneral SET [ManejaZeta] = @Valor;
    ELSE IF @Llave = N'ManejaConsola'
        UPDATE dbo.ConfiguracionGeneral SET [ManejaConsola] = @Valor;
    ELSE IF @Llave = N'ZetaAutomatica'
        UPDATE dbo.ConfiguracionGeneral SET [ZetaAutomatica] = @Valor;
    ELSE IF @Llave = N'HoraInicioZetaAutomatica'
        UPDATE dbo.ConfiguracionGeneral SET [HoraInicioZetaAutomatica] = @Valor;
    ELSE IF @Llave = N'HoraFinZetaAutomatica'
        UPDATE dbo.ConfiguracionGeneral SET [HoraFinZetaAutomatica] = @Valor;
    ELSE IF @Llave = N'VentasPorIslero'
        UPDATE dbo.ConfiguracionGeneral SET [VentasPorIslero] = @Valor;
    ELSE IF @Llave = N'ValidaFechaUTC'
        UPDATE dbo.ConfiguracionGeneral SET [ValidaFechaUTC] = @Valor;
    ELSE IF @Llave = N'UltimaFechaValidadaUTC'
        UPDATE dbo.ConfiguracionGeneral SET [UltimaFechaValidadaUTC] = @Valor;
    ELSE IF @Llave = N'NombreClientePredeterminado'
        UPDATE dbo.ConfiguracionGeneral SET [NombreClientePredeterminado] = @Valor;
    ELSE
        RAISERROR(N'SP_Bridge_ConfiguracionGeneral: llave no permitida.', 16, 1);
END;
""",
}

for name, content in files.items():
    path = root / name
    data = content.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    path.write_bytes(data)
    # Ensure trailing newline
    if not data.endswith(b"\n"):
        path.write_bytes(data + b"\n")
    print(f"Wrote {name} ({path.stat().st_size} bytes, LF={b'\\r' not in path.read_bytes()})")

print("Done", len(files))
