"""Contratos de tipos de parámetros SP — fuente INDEPENDIENTE de los procedimientos generados.

Origen de cada tipo (este módulo no lee archivos de procedimientos):
- INFORMATION_SCHEMA / columnas DEMO documentadas
- sys.parameters de SP legados
- contratos Python (app/modules/*/operations.py)
- SQL original de329bd (sentinels, CONVERT, TOP, (? = 0))
"""
from __future__ import annotations

# sp -> param -> (type, source)
INDEPENDENT_SIGNATURES: dict[str, dict[str, tuple[str, str]]] = {
    "SP_Inv_UpdateInventory": {
        "@p1": ("float", "Python InventoryUpdate.cantidad: float / Capturador double"),
        "@p2": ("int", "INFORMATION_SCHEMA.articuloexistencia_pv.idarticulo"),
        "@p3": ("int", "INFORMATION_SCHEMA.articuloexistencia_pv.idpuntoventa"),
        "@p4": ("int", "Python invoice_station() sentinel"),
        "@p5": ("int", "Python invoice_station() sentinel"),
        "@p6": ("int", "Python invoice_station() sentinel"),
        "@p7": ("int", "Python invoice_station() sentinel"),
    },
    "SP_Shift_OpenShift": {
        "@p1": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.FechaZeta"),
        "@p2": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Isla"),
        "@p3": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Fecha"),
        "@p4": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.HoraApertura"),
        "@p5": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.HoraCierre"),
        "@p6": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.Abierto"),
        "@p7": ("varchar(50)", "INFORMATION_SCHEMA.TurnoEmpleado.Identificacion"),
        "@p8": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoApertura"),
        "@p9": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoCierre"),
        "@p10": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Fecha"),
        "@p11": ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Isla"),
        "@p12": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoLecturasIniciales"),
        "@p13": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoLecturasFinales"),
        "@p14": ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoTotalOperaciones"),
        "@p15": ("varchar(200)", "INFORMATION_SCHEMA.TurnoEmpleado.Empleado"),
        "@p16": ("varchar(50)", "INFORMATION_SCHEMA.TurnoEmpleado.ContrasenaEmpleado"),
        "@p17": ("nvarchar(max)", "INFORMATION_SCHEMA.TurnoEmpleado.XMLApertura"),
    },
    "SP_Shift_OpenZeta": {
        "@p1": ("int", "INFORMATION_SCHEMA.JornadaZeta.Fecha"),
        "@p2": ("int", "INFORMATION_SCHEMA.JornadaZeta.HoraApertura"),
        "@p3": ("bit", "INFORMATION_SCHEMA.JornadaZeta.Abierta"),
        "@p4": ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoApertura"),
        "@p5": ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoCierre"),
        "@p6": ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoLecturasIniciales"),
        "@p7": ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoLecturasFinales"),
        "@p8": ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoTotalOperaciones"),
        "@p9": ("varchar(150)", "INFORMATION_SCHEMA.JornadaZeta.Empleado"),
        "@p10": ("varchar(50)", "INFORMATION_SCHEMA.JornadaZeta.ContrasenaEmpleado"),
        "@p11": ("bit", "INFORMATION_SCHEMA.JornadaZeta.ManejaConsola"),
        "@p12": ("bit", "INFORMATION_SCHEMA.JornadaZeta.GuardaVariacion"),
        "@p13": ("varchar(10)", "INFORMATION_SCHEMA.JornadaZeta.CodCapturadorApertura"),
    },
    "SP_Inv_SaleXml": {
        "@p1": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLFacturacion"),
        "@p2": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLFidelizacion"),
        "@p3": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLConsolidacion"),
        "@p4": ("int", "INFORMATION_SCHEMA.ControlProcesosPorVenta.IdFactura / CAST AS int"),
        "@p5": ("int", "INFORMATION_SCHEMA.ControlProcesosPorVenta.IdVenta"),
        "@p6": ("int", "INFORMATION_SCHEMA.ControlProcesosPorVenta.Isla"),
        "@p7": ("int", "INFORMATION_SCHEMA.ControlProcesosPorVenta.IdCentroVenta"),
        "@p8": ("int", "INFORMATION_SCHEMA.ConfiguracionInicial.IdCompania"),
    },
    "SP_Inv_CreditSaleXml": {
        "@p1": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLFacturacion"),
        "@p2": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLFidelizacion"),
        "@p3": ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLConsolidacion"),
    },
    "SP_Inv_CompleteInvoice": {
        "@p8": ("nvarchar(max)", "sys.parameters.SP_GET_FACTURAS_CLIENTE_COMPLETE.@IdsFacturaCliente"),
        "@p9": ("nvarchar(100)", "sys.parameters.SP_GET_FACTURAS_CLIENTE_COMPLETE.@IdDocumento"),
    },
    "SP_Inv_Lines": {
        "@p1": ("nvarchar(max)", "de329bd lines.sql: CONVERT(XML, ?) / ids XML"),
    },
    "SP_Inv_LoyaltyByInvoice": {
        "@p1": ("nvarchar(max)", "de329bd loyalty_by_invoice.sql: CONVERT(XML, ?)"),
    },
    "SP_Inv_PromotionsByInvoice": {
        "@p1": ("nvarchar(max)", "de329bd promotions_by_invoice.sql: CONVERT(XML, ?)"),
    },
    "SP_Inv_SalesByCodes": {
        "@p1": ("nvarchar(max)", "de329bd sales_by_codes.sql: CONVERT(XML, ?)"),
    },
    "SP_Shift_CloseShift": {
        "@p2": ("nvarchar(max)", "INFORMATION_SCHEMA.TurnoEmpleado.XMLCierre / CASE WHEN ? IS NULL"),
        "@p3": ("nvarchar(max)", "INFORMATION_SCHEMA.TurnoEmpleado.XMLCierre"),
    },
    "SP_Shift_OpenShifts": {
        "@IslasCsv": ("nvarchar(max)", "API CSV de islas enteras; filtro LIKE"),
    },
}

# nvarchar(100) justificados (no son fallback)
JUSTIFIED_NVARCHAR100 = {
    "SP_Inv_CompleteInvoice.@p9": "sys.parameters.SP_GET_FACTURAS_CLIENTE_COMPLETE.@IdDocumento",
}

# nvarchar(max) justificados (9)
JUSTIFIED_NVARCHAR_MAX = {
    "SP_Inv_CompleteInvoice.@p8": "sys.parameters.@IdsFacturaCliente nvarchar(max)",
    "SP_Inv_Lines.@p1": "CONVERT(XML, ?) payload ids",
    "SP_Inv_LoyaltyByInvoice.@p1": "CONVERT(XML, ?) payload ids",
    "SP_Inv_PromotionsByInvoice.@p1": "CONVERT(XML, ?) payload ids",
    "SP_Inv_SalesByCodes.@p1": "CONVERT(XML, ?) payload ids",
    "SP_Shift_CloseShift.@p2": "XMLCierre null-check / nvarchar(max)",
    "SP_Shift_CloseShift.@p3": "INFORMATION_SCHEMA.TurnoEmpleado.XMLCierre nvarchar(max)",
    "SP_Shift_OpenShift.@p17": "INFORMATION_SCHEMA.TurnoEmpleado.XMLApertura nvarchar(max)",
    "SP_Shift_OpenShifts.@IslasCsv": "CSV de islas; longitud variable",
}


def expected_types_flat() -> dict[str, dict[str, str]]:
    return {
        sp: {p: typ for p, (typ, _src) in params.items()}
        for sp, params in INDEPENDENT_SIGNATURES.items()
    }
