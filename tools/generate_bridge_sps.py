"""Genera sql/procedures/bridge/*.sql y deja listo el wiring de operations.py."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sql" / "procedures" / "bridge"
OUT.mkdir(parents=True, exist_ok=True)

FILES: dict[str, str] = {}

FILES["SP_Bridge_IdentificadorAutomotor.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_IdentificadorAutomotor
    @IdCompania int,
    @Rom varchar(64)
WITH ENCRYPTION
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
"""

FILES["SP_Bridge_TurnoResumen.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_TurnoResumen
    @IdTurno int
WITH ENCRYPTION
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
"""

FILES["SP_Bridge_GastoTurnoDetalle.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_GastoTurnoDetalle
WITH ENCRYPTION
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
"""

FILES["SP_Bridge_AuditoriaContingencia.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_AuditoriaContingencia
    @Operacion nvarchar(20),
    @Fecha varchar(32) = NULL,
    @Proceso varchar(128) = NULL,
    @Usuario varchar(128) = NULL,
    @Descripcion varchar(1024) = NULL
WITH ENCRYPTION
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
        INSERT INTO dbo.AuditoriaContingencia (Fecha, Proceso, Usuario, Descripcion)
        VALUES (@Fecha, @Proceso, @Usuario, @Descripcion);
        RETURN;
    END;
    RAISERROR(N'SP_Bridge_AuditoriaContingencia: operacion no soportada.', 16, 1);
END;
"""

FILES["SP_Bridge_BolsaTurno.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_BolsaTurno
    @IdTurno int,
    @CodigoBolsa varchar(32),
    @ValorBillete float,
    @ValorMoneda float,
    @FechaZeta varchar(32),
    @HoraTurno varchar(32),
    @Sincronizo int,
    @Nota varchar(512)
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.BolsasTurno
    (IdTurno, CodigoBolsa, ValorBillete, ValorMoneda, FechaZeta, HoraTurno, Sincronizo, Nota)
    VALUES (@IdTurno, @CodigoBolsa, @ValorBillete, @ValorMoneda, @FechaZeta, @HoraTurno, @Sincronizo, @Nota);
END;
"""

FILES["SP_Bridge_FormaPagoDetalleVenta.sql"] = """\
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_FormaPagoDetalleVenta
    @IdVenta int,
    @IdTurno int,
    @IdVentaAdicional int,
    @Valor float
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.FormaPagoDetalleVenta (IdVenta, IdTurno, IdVentaAdicional, Valor)
    VALUES (@IdVenta, @IdTurno, @IdVentaAdicional, @Valor);
END;
"""

FILES["SP_Bridge_MovimientoFidelizacion.sql"] = """\
-- Tabla MovimientoFidelizacion ausente en DEMO; tipos por contrato FlexibleParameters.
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_MovimientoFidelizacion
    @IdTurno int = NULL,
    @IdDocumento nvarchar(50) = NULL,
    @Acumulado bit = NULL,
    @Redimido bit = NULL,
    @BalanceActual decimal(18,6) = NULL,
    @PuntosActivos decimal(18,6) = NULL,
    @IdentificacionFidelizado nvarchar(50) = NULL,
    @NombreFidelizado nvarchar(200) = NULL,
    @Mensaje nvarchar(500) = NULL,
    @Fecha datetime = NULL,
    @ValorRedimido decimal(18,6) = NULL,
    @IdTransaccion varchar(50) = NULL,
    @Estado int = NULL,
    @ValorAcumulado decimal(18,6) = NULL,
    @IdTipoIdentificacion int = NULL,
    @TipoPrograma nvarchar(50) = NULL,
    @IdTipoIdentificacionPromocion int = NULL,
    @NombreClientePromocion nvarchar(200) = NULL,
    @IdentificacionPromocion nvarchar(50) = NULL,
    @IdTipoVehiculo int = NULL
WITH ENCRYPTION
AS
BEGIN
    INSERT INTO dbo.MovimientoFidelizacion
    (IdTurno, IdDocumento, Acumulado, Redimido, BalanceActual, PuntosActivos,
     IdentificacionFidelizado, NombreFidelizado, Mensaje, Fecha, ValorRedimido,
     IdTransaccion, Estado, ValorAcumulado, IdTipoIdentificacion, TipoPrograma,
     IdTipoIdentificacionPromocion, NombreClientePromocion, IdentificacionPromocion, IdTipoVehiculo)
    VALUES (@IdTurno, @IdDocumento, @Acumulado, @Redimido, @BalanceActual, @PuntosActivos,
            @IdentificacionFidelizado, @NombreFidelizado, @Mensaje, @Fecha, @ValorRedimido,
            @IdTransaccion, @Estado, @ValorAcumulado, @IdTipoIdentificacion, @TipoPrograma,
            @IdTipoIdentificacionPromocion, @NombreClientePromocion, @IdentificacionPromocion, @IdTipoVehiculo);
END;
"""

FILES["SP_Bridge_FacturasConvertidas.sql"] = """\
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
"""

FILES["SP_Bridge_FacturasTurno.sql"] = """\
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
"""

FILES["SP_Bridge_ConfiguracionGeneral.sql"] = """\
-- Valor flexible; longitud alineada a NombreClientePredeterminado varchar(200) en DEMO.
CREATE OR ALTER PROCEDURE dbo.SP_Bridge_ConfiguracionGeneral
    @Llave varchar(100),
    @Valor varchar(200)
WITH ENCRYPTION
AS
BEGIN
    IF @Llave = N'ManejaZeta' UPDATE dbo.ConfiguracionGeneral SET ManejaZeta = @Valor;
    ELSE IF @Llave = N'ManejaConsola' UPDATE dbo.ConfiguracionGeneral SET ManejaConsola = @Valor;
    ELSE IF @Llave = N'ZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET ZetaAutomatica = @Valor;
    ELSE IF @Llave = N'HoraInicioZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET HoraInicioZetaAutomatica = @Valor;
    ELSE IF @Llave = N'HoraFinZetaAutomatica' UPDATE dbo.ConfiguracionGeneral SET HoraFinZetaAutomatica = @Valor;
    ELSE IF @Llave = N'VentasPorIslero' UPDATE dbo.ConfiguracionGeneral SET VentasPorIslero = @Valor;
    ELSE IF @Llave = N'ValidaFechaUTC' UPDATE dbo.ConfiguracionGeneral SET ValidaFechaUTC = @Valor;
    ELSE IF @Llave = N'UltimaFechaValidadaUTC' UPDATE dbo.ConfiguracionGeneral SET UltimaFechaValidadaUTC = @Valor;
    ELSE IF @Llave = N'NombreClientePredeterminado' UPDATE dbo.ConfiguracionGeneral SET NombreClientePredeterminado = @Valor;
    ELSE RAISERROR(N'Llave de ConfiguracionGeneral no permitida', 16, 1);
END;
"""


def main():
    for name, content in FILES.items():
        path = OUT / name
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {path.relative_to(ROOT)} ({len(content)} bytes)")
    print(f"TOTAL {len(FILES)} bridge procedures")


if __name__ == "__main__":
    main()
