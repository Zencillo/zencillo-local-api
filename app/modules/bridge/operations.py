"""Operaciones de puente para migraciones API_ONLY pendientes."""
from datetime import datetime
from decimal import Decimal
from xml.etree.ElementTree import Element, SubElement, tostring

from app.core.database import SqlDatabase
from app.core.registry import Operation
from app.modules.article.operations import SqlAffectedRows
from app.modules.invoice.operations import FlexibleParameters, SqlRow
from app.schemas import NoParameters, StrictModel
from pydantic import Field


def _sql_datetime(value):
    if isinstance(value, str):
        return datetime.fromisoformat(value)
    return value


def _sql_datetime_text(value):
    parsed = _sql_datetime(value)
    return parsed.strftime('%Y-%m-%d %H:%M:%S') if isinstance(parsed, datetime) else parsed


class BagInsert(StrictModel):
    idTurno: int
    codigoBolsa: str = Field(max_length=32)
    valorBillete: float
    valorMoneda: float
    fechaZeta: str = Field(max_length=32)
    horaTurno: str = Field(max_length=32)
    sincronizo: int
    nota: str = Field(max_length=512)


class AuditInsert(StrictModel):
    fecha: str = Field(max_length=32)
    proceso: str = Field(max_length=128)
    usuario: str = Field(max_length=128)
    descripcion: str = Field(max_length=1024)


class DispatchState(StrictModel):
    idPredespachoCliente: int
    estado: int


class PaymentMethodInsert(StrictModel):
    idFormaPago: int
    nombre: str = Field(max_length=128)
    codigo: int


class AccumulatorUpdate(StrictModel):
    idTurno: int
    codFp: str = Field(max_length=32)
    valor: float


class PaymentDetailSale(StrictModel):
    idVenta: int
    idTurno: int
    idVentaAdicional: int
    valor: float


class MedianetConfig(StrictModel):
    ip: str = Field(max_length=64)
    mascara: str = Field(max_length=64)
    gateway: str = Field(max_length=64)
    hostPrinciR1Ip: str = Field(max_length=64)
    hostPrinciR1Puerto: str = Field(max_length=16)
    hostAlterR1Ip: str = Field(max_length=64)
    hostAlterR1Puerto: str = Field(max_length=16)
    hostPrinciR2Ip: str = Field(max_length=64)
    hostPrinciR2Puerto: str = Field(max_length=16)
    hostAlterR2Ip: str = Field(max_length=64)
    hostAlterR2Puerto: str = Field(max_length=16)
    puertoEscucha: str = Field(max_length=16)
    id: int | None = None


class AutomotorKey(StrictModel):
    idCompania: int
    rom: str = Field(min_length=1, max_length=64)


class ShiftIdParam(StrictModel):
    idTurno: int


class IslandCodeParam(StrictModel):
    codigoIsla: int


class ConvertedInvoiceFilter(StrictModel):
    idTurno: int | None = None
    idFacturaCliente: int | None = None


class ShiftInvoiceFilter(StrictModel):
    idTipoDocumento: int
    nMinutosMaximo: int = Field(ge=0, le=10080)
    topN: int = Field(ge=1, le=500)
    idDocumento: str | None = Field(default=None, max_length=64)
    idTurno: int | None = None
    identificacionCliente: str | None = Field(default=None, max_length=64)
    tipoVentaExcluido: str | None = Field(default=None, max_length=32)
    codigoIsla: str | None = Field(default=None, max_length=16)
    numeroFactura: str | None = Field(default=None, max_length=64)


class GeneralConfigKey(StrictModel):
    llave: str = Field(min_length=1, max_length=64, pattern=r'^[A-Za-z][A-Za-z0-9_]*$')
    valor: str | int | float | bool


class InvoicePaymentSimple(StrictModel):
    idFacturaCliente: int
    idFormaPago: int
    formasPago: str = Field(max_length=200)
    idTurno: int
    codFp: str = Field(max_length=32)
    valor: float
    idDocumento: int
    idCompania: int
    idCentroVenta: int
    codigoCara: int
    xmlConsolidador: str = Field(max_length=65536)
    xmlFactura: str = Field(max_length=65536)
    sincronizada: bool
    codigoIsla: int
    esUpdate: bool


_GENERAL_CONFIG_KEYS = frozenset({
    'ManejaZeta', 'ManejaConsola', 'ZetaAutomatica',
    'HoraInicioZetaAutomatica', 'HoraFinZetaAutomatica',
    'VentasPorIslero', 'ValidaFechaUTC', 'UltimaFechaValidadaUTC',
    'NombreClientePredeterminado',
})


def bridge_read_operations(db: SqlDatabase) -> dict[str, Operation]:
    def plates():
        return db.read(
            "EXEC dbo.SP_ClientePlacaOffline @Operacion=N'LIST'",
            SqlRow,
        )

    def automotor(*, idCompania: int, rom: str):
        return db.read(
            "EXEC dbo.SP_Bridge_IdentificadorAutomotor @IdCompania=?, @Rom=?",
            SqlRow,
            parameters=(idCompania, rom),
        )

    def shift_summary(*, idTurno: int):
        return db.read(
            "EXEC dbo.SP_Bridge_TurnoResumen @IdTurno=?",
            SqlRow,
            parameters=(idTurno,),
        )

    def expenses():
        return db.read(
            "EXEC dbo.SP_Bridge_GastoTurnoDetalle",
            SqlRow,
        )

    def audits():
        return db.read(
            "EXEC dbo.SP_Bridge_AuditoriaContingencia @Operacion=N'LIST'",
            SqlRow,
        )

    def prices_by_island(*, codigoIsla: int):
        return db.read(
            "EXEC dbo.SP_ArticuloPrecioProgramado @Operacion=N'LIST_BY_ISLA', @CodigoIsla=?",
            SqlRow,
            parameters=(codigoIsla,),
        )

    def converted(**values):
        return db.read(
            "EXEC dbo.SP_Bridge_FacturasConvertidas @IdTurno=?, @IdFacturaCliente=?",
            SqlRow,
            parameters=(values.get('idTurno'), values.get('idFacturaCliente')),
        )

    def shift_invoices(**values):
        return db.read(
            "EXEC dbo.SP_Bridge_FacturasTurno "
            "@IdTipoDocumento=?, @NMinutosMaximo=?, @TopN=?, "
            "@IdDocumento=?, @IdTurno=?, @IdentificacionCliente=?, "
            "@TipoVentaExcluido=?, @CodigoIsla=?, @NumeroFactura=?",
            SqlRow,
            parameters=(
                values['idTipoDocumento'],
                values['nMinutosMaximo'],
                values['topN'],
                values.get('idDocumento'),
                values.get('idTurno'),
                values.get('identificacionCliente'),
                values.get('tipoVentaExcluido'),
                values.get('codigoIsla'),
                values.get('numeroFactura'),
            ),
        )

    return {
        'ListarPlacasClienteOffline': (NoParameters, plates),
        'ConsultarIdentificadorAutomotor': (AutomotorKey, automotor),
        'ConsultarTurnoResumido': (ShiftIdParam, shift_summary),
        'ListarGastosTurnoDetalle': (NoParameters, expenses),
        'ListarAuditoriaContingencia': (NoParameters, audits),
        'ListarPreciosProgramadosPorIsla': (IslandCodeParam, prices_by_island),
        'ListarFacturasClienteConvertidas': (ConvertedInvoiceFilter, converted),
        'ConsultarFacturaClienteConvertida': (ConvertedInvoiceFilter, converted),
        'ListarFacturasClienteTurno': (ShiftInvoiceFilter, shift_invoices),
    }


def bridge_write_operations(db: SqlDatabase) -> dict[str, Operation]:
    def affected(sql, params):
        count = db.write([(sql, params)], count_rows=True)
        return [SqlAffectedRows(affectedRows=count)]

    def insert_bag(**values):
        return affected(
            "EXEC dbo.SP_Bridge_BolsaTurno "
            "@IdTurno=?, @CodigoBolsa=?, @ValorBillete=?, @ValorMoneda=?, "
            "@FechaZeta=?, @HoraTurno=?, @Sincronizo=?, @Nota=?",
            (values['idTurno'], values['codigoBolsa'], values['valorBillete'],
             values['valorMoneda'], values['fechaZeta'], values['horaTurno'],
             values['sincronizo'], values['nota']),
        )

    def insert_audit(**values):
        return affected(
            "EXEC dbo.SP_Bridge_AuditoriaContingencia "
            "@Operacion=N'INSERT', @Fecha=?, @Proceso=?, @Usuario=?, @Descripcion=?",
            (values['fecha'], values['proceso'], values['usuario'],
             values['descripcion']),
        )

    def update_dispatch(**values):
        return affected(
            "EXEC dbo.SP_Predespacho @Operacion=N'SET_STATE', "
            "@IdPredespachoCliente=?, @Estado=?",
            (values['idPredespachoCliente'], values['estado']),
        )

    def insert_payment_method(**values):
        return affected(
            "EXEC dbo.InsertarFormaPagoSiNoExiste "
            "@IdFormaPago = ?, @Nombre = ?, @Codigo = ?",
            (values['idFormaPago'], values['nombre'], values['codigo']),
        )

    def update_accumulator(**values):
        return affected(
            "EXEC dbo.actualizarAcumuladoraFormaPago "
            "@IdTurno = ?, @CodFp = ?, @Valor = ?",
            (values['idTurno'], values['codFp'], values['valor']),
        )

    def insert_payment_sale(**values):
        return affected(
            "EXEC dbo.SP_Bridge_FormaPagoDetalleVenta "
            "@IdVenta=?, @IdTurno=?, @IdVentaAdicional=?, @Valor=?",
            (values['idVenta'], values['idTurno'], values['idVentaAdicional'],
             values['valor']),
        )

    def save_medianet(**values):
        return affected(
            "EXEC dbo.sp_GuardarConfiguracionMediaNet "
            "@id = ?, @ip = ?, @mascara = ?, @gateway = ?, "
            "@hostPrinciR1Ip = ?, @hostPrinciR1Puerto = ?, "
            "@hostAlterR1Ip = ?, @hostAlterR1Puerto = ?, "
            "@hostPrinciR2Ip = ?, @hostPrinciR2Puerto = ?, "
            "@hostAlterR2Ip = ?, @hostAlterR2Puerto = ?, "
            "@puertoEscucha = ?",
            (values.get('id'), values['ip'], values['mascara'], values['gateway'],
             values['hostPrinciR1Ip'], values['hostPrinciR1Puerto'],
             values['hostAlterR1Ip'], values['hostAlterR1Puerto'],
             values['hostPrinciR2Ip'], values['hostPrinciR2Puerto'],
             values['hostAlterR2Ip'], values['hostAlterR2Puerto'],
             values['puertoEscucha']),
        )

    def insert_payment_detail(**values):
        values['fechaTransaccion'] = _sql_datetime_text(values.get('fechaTransaccion'))
        keys = (
            'idVenta', 'idTurno', 'identificacionRed', 'codigoRespuestaActor',
            'mensajeRespuesta', 'secuencialTransaccion', 'numeroLote',
            'horaTransaccion', 'fechaTransaccion', 'numeroAutorizacion', 'tid',
            'mid', 'valorInteres', 'mensajeImpresion', 'codigoBanco',
            'nombreBanco', 'nombreGrupoTarjeta', 'modoLectura',
            'nombreTarjetaHabiente', 'montoFijo', 'identificadorAplicacion',
            'aid', 'tipoCrigtograma', 'pin', 'arqc', 'numeroTarjetaTruncado',
            'fechaVencimientoTarjeta', 'numeroTarjetaEncriptada', 'impuesto',
            'baseConImpuesto', 'baseSinImpuesto', 'montoImpuesto', 'montoTotal',
            'idFormaPago', 'host', 'hostName', 'tipoTarjeta', 'tipoVenta',
            'numeroTarjeta', 'loteAbierto', 'nombreTH', 'aprobacion',
            'idTerminal', 'numeroReferencia', 'codigoReferencia', 'idComercio',
            'diferidoyQuickPayment', 'reservado', 'archivoFirma', 'tvr', 'tsi',
            'idCashBack', 'anulada', 'multiplesVentas',
        )
        params = tuple(values.get(key) for key in keys)
        db.write([(
            "EXEC dbo.sp_InsertarFormaPagoDetalle "
            "@IdVenta=?, @IdTurno=?, @IdentificacionRed=?, "
            "@CodigoRespuestaActor=?, @MensajeRespuesta=?, "
            "@SecuencialTransaccion=?, @NumeroLote=?, @HoraTransaccion=?, "
            "@FechaTransaccion=?, @NumeroAutorizacion=?, @TID=?, @MID=?, "
            "@ValorInteres=?, @MensajeImpresion=?, @CodigoBanco=?, "
            "@NombreBanco=?, @NombreGrupoTarjeta=?, @ModoLectura=?, "
            "@NombreTarjetaHabiente=?, @MontoFijo=?, "
            "@IdentificadorAplicacion=?, @AID=?, @TipoCrigtograma=?, "
            "@PIN=?, @ARQC=?, @NumeroTarjetaTruncado=?, "
            "@FechaVencimientoTarjeta=?, @NumeroTarjetaEncriptada=?, "
            "@Impuesto=?, @BaseConImpuesto=?, @BaseSinImpuesto=?, "
            "@MontoImpuesto=?, @MontoTotal=?, @IdFormaPago=?, @Host=?, "
            "@HostName=?, @TipoTarjeta=?, @TipoVenta=?, @NumeroTarjeta=?, "
            "@LoteAbierto=?, @NombreTH=?, @Aprobacion=?, @IdTerminal=?, "
            "@NumeroReferencia=?, @CodigoReferencia=?, @IdComercio=?, "
            "@DiferidoyQuickPayment=?, @Reservado=?, @ArchivoFirma=?, "
            "@TVR=?, @TSI=?, @IdCashBack=?, @Anulada=?, @MultiplesVentas=?",
            params,
        )], count_rows=False)
        return [SqlAffectedRows(affectedRows=1)]

    def insert_payment_other(**values):
        values['fechaTransaccion'] = _sql_datetime_text(values.get('fechaTransaccion'))
        keys = (
            'idTurno', 'idVenta', 'idCashBack', 'identificacionRed',
            'codigoRespuestaActor', 'mensajeRespuesta', 'secuencialTransaccion',
            'numeroLote', 'horaTransaccion', 'fechaTransaccion',
            'numeroAutorizacion', 'tid', 'mid', 'valorInteres',
            'mensajeImpresion', 'codigoBanco', 'nombreBanco',
            'nombreGrupoTarjeta', 'modoLectura', 'nombreTarjetaHabiente',
            'montoFijo', 'identificadorAplicacion', 'aid', 'tipoCrigtograma',
            'pin', 'arqc', 'numeroTarjetaTruncado', 'fechaVencimientoTarjeta',
            'numeroTarjetaEncriptada', 'impuesto', 'baseConImpuesto',
            'baseSinImpuesto', 'montoImpuesto', 'montoTotal', 'idFormaPago',
            'host', 'hostName', 'tipoTarjeta', 'tipoVenta', 'numeroTarjeta',
            'loteAbierto', 'nombreTH', 'aprobacion', 'idTerminal',
            'numeroReferencia', 'codigoReferencia', 'idComercio',
            'diferidoyQuickPayment', 'reservado', 'archivoFirma', 'tvr', 'tsi',
            'anulada', 'multiplesVentas',
        )
        names = (
            '@IdTurno', '@IdVenta', '@IdCashBack', '@IdentificacionRed',
            '@CodigoRespuestaActor', '@MensajeRespuesta', '@SecuencialTransaccion',
            '@NumeroLote', '@HoraTransaccion', '@FechaTransaccion',
            '@NumeroAutorizacion', '@TID', '@MID', '@ValorInteres',
            '@MensajeImpresion', '@CodigoBanco', '@NombreBanco',
            '@NombreGrupoTarjeta', '@ModoLectura', '@NombreTarjetaHabiente',
            '@MontoFijo', '@IdentificadorAplicacion', '@AID', '@TipoCrigtograma',
            '@PIN', '@ARQC', '@NumeroTarjetaTruncado', '@FechaVencimientoTarjeta',
            '@NumeroTarjetaEncriptada', '@Impuesto', '@BaseConImpuesto',
            '@BaseSinImpuesto', '@MontoImpuesto', '@MontoTotal', '@IdFormaPago',
            '@Host', '@HostName', '@TipoTarjeta', '@TipoVenta', '@NumeroTarjeta',
            '@LoteAbierto', '@NombreTH', '@Aprobacion', '@IdTerminal',
            '@NumeroReferencia', '@CodigoReferencia', '@IdComercio',
            '@DiferidoyQuickPayment', '@Reservado', '@ArchivoFirma', '@TVR', '@TSI',
            '@Anulada', '@MultiplesVentas',
        )
        sql = 'EXEC dbo.sp_InsertarFormaPagoDetalleOtros ' + ', '.join(
            f'{name}=?' for name in names
        )
        db.write([(sql, tuple(values.get(key) for key in keys))], count_rows=False)
        return [SqlAffectedRows(affectedRows=1)]

    def insert_loyalty(**values):
        fecha = _sql_datetime(values.get('fecha'))
        db.write([(
            "EXEC dbo.SP_Bridge_MovimientoFidelizacion "
            "@IdDocumento=?, @Acumulado=?, @Redimido=?, @BalanceActual=?, "
            "@PuntosActivos=?, @IdentificacionFidelizado=?, @NombreFidelizado=?, "
            "@Mensaje=?, @Fecha=?, @ValorRedimido=?, @IdTransaccion=?, "
            "@Estado=?, @ValorAcumulado=?, @IdTipoIdentificacion=?, "
            "@TipoPrograma=?, @IdTipoIdentificacionPromocion=?, "
            "@NombreClientePromocion=?, @IdentificacionPromocion=?, "
            "@IdTipoVehiculo=?",
            (
                values.get('idDocumento'),
                values.get('acumulado'), values.get('redimido'),
                values.get('balanceActual'), values.get('puntosActivos'),
                values.get('identificacionFidelizado'),
                values.get('nombreFidelizado'), values.get('mensaje'),
                fecha, values.get('valorRedimido'),
                values.get('idTransaccion'), values.get('estado'),
                values.get('valorAcumulado'),
                values.get('idtipoidentificacion'),
                values.get('tipoPrograma'),
                values.get('idTipoIdentificacionPromocion'),
                values.get('nombreClientePromocion'),
                values.get('identificacionPromocion'),
                values.get('idTipoVehiculo'),
            ),
        )], count_rows=False)
        return [SqlAffectedRows(affectedRows=1)]

    def accumulator_batch(**values):
        items = values.get('items') or []
        statements = []
        for item in items:
            statements.append((
                "EXEC dbo.actualizarAcumuladoraFormaPago "
                "@IdTurno = ?, @CodFp = ?, @Valor = ?",
                (values['idTurno'], item.get('codFp') or item.get('codigo'),
                 item.get('valor')),
            ))
        if not statements:
            return [SqlAffectedRows(affectedRows=0)]
        count = db.write(statements, count_rows=True)
        return [SqlAffectedRows(affectedRows=count)]

    def delete_prices(*, codigoIsla: int):
        return affected(
            "EXEC dbo.SP_ArticuloPrecioProgramado "
            "@Operacion=N'DELETE_BY_ISLA', @CodigoIsla=?",
            (codigoIsla,),
        )

    def update_general(*, llave: str, valor):
        from app.errors import ApiError
        if llave not in _GENERAL_CONFIG_KEYS:
            raise ApiError(400, 'INVALID_PARAMETERS', 'Llave de ConfiguracionGeneral no permitida')
        return affected(
            "EXEC dbo.SP_Bridge_ConfiguracionGeneral @Llave=?, @Valor=?",
            (llave, valor),
        )

    def update_invoice_payment(**values):
        return affected(
            "EXEC dbo.actualizarFacturaClienteYFormasPago "
            "@IDFacturaCliente=?, @IDFormaPago=?, @FormasPago=?, "
            "@IdTurno=?, @CodFp=?, @Valor=?, @IdDocumento=?, "
            "@IdCompania=?, @IdCentroVenta=?, @CodigoCara=?, "
            "@IdUltimaVenta=?, @XMLConsolidador=?, @XMLFactura=?, "
            "@Sincronizada=?, @CodigoIsla=?, @IdVenta=?, @EsUpdate=?",
            (
                values['idFacturaCliente'], values['idFormaPago'],
                values['formasPago'], values['idTurno'], values['codFp'],
                values['valor'], values['idDocumento'], values['idCompania'],
                values['idCentroVenta'], values['codigoCara'],
                values['idDocumento'], values['xmlConsolidador'],
                values['xmlFactura'], int(values['sincronizada']),
                values['codigoIsla'], values['idDocumento'],
                int(values['esUpdate']),
            ),
        )

    def change_invoice_payment(**values):
        formas_pago = Element('FormasPago')
        for item in values['formasPagoAcumulador']:
            SubElement(
                formas_pago,
                'Item',
                CodFp=str(item['codigo']),
                Valor=str(item['valor']),
            )
        valor = Decimal(str(values['valor']))
        db.write([(
            "EXEC dbo.sp_CambiarFormaPagoFacturaCompleto "
            "@IDFacturaCliente=?, @IDFormaPago=?, @FormasPago=?, "
            "@IdTurno=?, @CodFp=?, @Valor=?, @IdDocumento=?, "
            "@IdCompania=?, @IdCentroVenta=?, @CodigoCara=?, "
            "@IdUltimaVenta=?, @XMLConsolidador=?, @XMLFactura=?, "
            "@Sincronizada=?, @CodigoIsla=?, @IdVenta=?, @EsUpdate=1, "
            "@CodFpOriginal=?, @ValorReverso=?, @FormasPagoXml=?",
            (
                values['idFacturaCliente'], values['idFormaPago'],
                values['formasPago'], values['idTurno'], values['codFp'],
                valor, values['idDocumento'], values['idCompania'],
                values['idCentroVenta'], values['codigoCara'],
                values['idDocumento'], values['xmlConsolidador'],
                values['xmlFactura'], int(values['sincronizada']),
                values['codigoIsla'], values['idDocumento'],
                values['codFpOriginal'], -valor,
                tostring(formas_pago, encoding='unicode'),
            ),
        )], count_rows=False)
        return [SqlAffectedRows(affectedRows=1)]

    return {
        'InsertarBolsaTurno': (BagInsert, insert_bag),
        'InsertarAuditoriaContingencia': (AuditInsert, insert_audit),
        'ActualizarEstadoPredespachoCliente': (DispatchState, update_dispatch),
        'InsertarFormaPagoSiNoExiste': (PaymentMethodInsert, insert_payment_method),
        'ActualizarAcumuladoraFormaPago': (AccumulatorUpdate, update_accumulator),
        'ActualizarAcumuladoraFormaPagoBatch': (FlexibleParameters, accumulator_batch),
        'InsertarFormaPagoDetalleVenta': (PaymentDetailSale, insert_payment_sale),
        'GuardarConfiguracionMediaNet': (MedianetConfig, save_medianet),
        'InsertarFormaPagoDetalle': (FlexibleParameters, insert_payment_detail),
        'InsertarFormaPagoDetalleOtros': (FlexibleParameters, insert_payment_other),
        'InsertarMovimientoFidelizacion': (FlexibleParameters, insert_loyalty),
        'EliminarPreciosProgramadosPorIsla': (IslandCodeParam, delete_prices),
        'ActualizarConfiguracionGeneralLlave': (GeneralConfigKey, update_general),
        'ActualizarFacturaClienteYFormasPago': (InvoicePaymentSimple, update_invoice_payment),
        'CambiarFormaPagoFactura': (FlexibleParameters, change_invoice_payment),
    }
