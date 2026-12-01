"""Pruebas focalizadas DEMO para License/Shift/Invoice/Bridge (solo lectura + writes recuperables)."""
from __future__ import annotations

import argparse
from contextlib import closing

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require


def scalar(cursor, sql, params=()):
    cursor.execute(sql, *params)
    row = cursor.fetchone()
    return None if row is None else row[0]


def fetch_all(cursor, sql, params=()):
    cursor.execute(sql, *params)
    cols = [c[0] for c in (cursor.description or [])]
    rows = [tuple(r) for r in cursor.fetchall()]
    return cols, rows


def table_exists(cursor, name: str) -> bool:
    cursor.execute("SELECT OBJECT_ID(?)", f"dbo.{name}")
    row = cursor.fetchone()
    return row is not None and row[0] is not None


def smoke_reads(cursor):
    checks = [
        ("SP_Lic_GeneralStartup", "EXEC dbo.SP_Lic_GeneralStartup"),
        ("SP_Lic_PosStartup", "EXEC dbo.SP_Lic_PosStartup"),
        ("SP_Lic_ListLoyaltyTypes", "EXEC dbo.SP_Lic_ListLoyaltyTypes"),
        ("SP_Lic_PrinterConfiguration", "EXEC dbo.SP_Lic_PrinterConfiguration"),
        ("SP_Lic_RdConfiguration", "EXEC dbo.SP_Lic_RdConfiguration"),
        ("SP_Shift_ZetaFollowup", "EXEC dbo.SP_Shift_ZetaFollowup"),
        ("SP_ClientePlacaOffline LIST", "EXEC dbo.SP_ClientePlacaOffline @Operacion=N'LIST'"),
        ("SP_Bridge_GastoTurnoDetalle", "EXEC dbo.SP_Bridge_GastoTurnoDetalle"),
        ("SP_Bridge_FacturasConvertidas",
         "EXEC dbo.SP_Bridge_FacturasConvertidas @IdTurno=NULL, @IdFacturaCliente=NULL"),
    ]
    for name, sql in checks:
        cols, rows = fetch_all(cursor, sql)
        print(f"{name}: OK rows={len(rows)} cols={len(cols)}")

    if table_exists(cursor, "AuditoriaContingencia"):
        cols, rows = fetch_all(
            cursor,
            "EXEC dbo.SP_Bridge_AuditoriaContingencia @Operacion=N'LIST'",
        )
        print(f"SP_Bridge_AuditoriaContingencia LIST: OK rows={len(rows)}")
    else:
        print("SP_Bridge_AuditoriaContingencia LIST: SKIP (tabla ausente en DEMO)")

    cursor.execute("EXEC dbo.SP_Lic_RefreshDemoGuard")
    print("SP_Lic_RefreshDemoGuard: OK")


def smoke_shift_open(cursor):
    isla = scalar(
        cursor,
        "SELECT TOP 1 CodigoIsla FROM dbo.ConfiguracionInicial ORDER BY CodigoIsla",
    )
    if isla is None:
        print("SP_Shift_OpenShifts: SKIP (sin ConfiguracionInicial)")
        return
    cols, rows = fetch_all(
        cursor, "EXEC dbo.SP_Shift_OpenShifts @IslasCsv=?", (str(int(isla)),)
    )
    print(f"SP_Shift_OpenShifts: OK isla={isla} rows={len(rows)} cols={len(cols)}")


def smoke_prices_bridge(cursor):
    isla = scalar(
        cursor,
        "SELECT TOP 1 CodigoIsla FROM dbo.ArticuloPrecioProgramado ORDER BY CodigoIsla",
    )
    if isla is None:
        # fallback station island
        isla = scalar(
            cursor,
            "SELECT TOP 1 CodigoIsla FROM dbo.ConfiguracionInicial ORDER BY CodigoIsla",
        )
    if isla is None:
        print("LIST_BY_ISLA: SKIP")
        return
    cols, rows = fetch_all(
        cursor,
        "EXEC dbo.SP_ArticuloPrecioProgramado @Operacion=N'LIST_BY_ISLA', @CodigoIsla=?",
        (int(isla),),
    )
    print(f"SP_ArticuloPrecioProgramado LIST_BY_ISLA: OK isla={isla} rows={len(rows)}")


def smoke_turno_resumen(cursor):
    turno = scalar(
        cursor,
        "SELECT TOP 1 IdTurno FROM dbo.TurnoEmpleado ORDER BY IdTurno DESC",
    )
    if turno is None:
        print("SP_Bridge_TurnoResumen: SKIP")
        return
    cols, rows = fetch_all(
        cursor, "EXEC dbo.SP_Bridge_TurnoResumen @IdTurno=?", (int(turno),)
    )
    assert len(rows) == 1
    print(f"SP_Bridge_TurnoResumen: OK idTurno={turno} cols={cols}")


def smoke_facturas_turno(cursor):
    cols, rows = fetch_all(
        cursor,
        "EXEC dbo.SP_Bridge_FacturasTurno "
        "@IdTipoDocumento=?, @NMinutosMaximo=?, @TopN=?, "
        "@IdDocumento=NULL, @IdTurno=NULL, @IdentificacionCliente=NULL, "
        "@TipoVentaExcluido=NULL, @CodigoIsla=NULL, @NumeroFactura=NULL",
        (1, 0, 5),
    )
    print(f"SP_Bridge_FacturasTurno: OK rows={len(rows)} cols={len(cols)}")


def recoverable_writes(cursor, connection):
    if table_exists(cursor, "AuditoriaContingencia"):
        marker = "ZS_API_TEST_BRIDGE_AUDIT"
        cursor.execute(
            "DELETE FROM dbo.AuditoriaContingencia WHERE proceso = ?", marker,
        )
        cursor.execute(
            "EXEC dbo.SP_Bridge_AuditoriaContingencia "
            "@Operacion=N'INSERT', @Fecha=?, @Proceso=?, @Usuario=?, @Descripcion=?",
            "2099-01-01", marker, "api_test", "demo_recoverable",
        )
        rc = cursor.rowcount
        cursor.execute(
            "SELECT COUNT(*) FROM dbo.AuditoriaContingencia WHERE proceso = ?", marker,
        )
        count = cursor.fetchone()[0]
        cursor.execute(
            "DELETE FROM dbo.AuditoriaContingencia WHERE proceso = ?", marker,
        )
        connection.commit()
        assert count >= 1
        print(f"SP_Bridge_AuditoriaContingencia INSERT: rowcount={rc} cleaned OK")
    else:
        print("SP_Bridge_AuditoriaContingencia INSERT: SKIP (tabla ausente en DEMO)")

    cursor.execute("SELECT TOP 1 ManejaZeta FROM dbo.ConfiguracionGeneral")
    row = cursor.fetchone()
    if row is None:
        print("SP_Bridge_ConfiguracionGeneral: SKIP")
        return
    original = row[0]
    probe = 0 if original else 1
    cursor.execute(
        "EXEC dbo.SP_Bridge_ConfiguracionGeneral @Llave=?, @Valor=?",
        "ManejaZeta", probe,
    )
    rc = cursor.rowcount
    cursor.execute(
        "EXEC dbo.SP_Bridge_ConfiguracionGeneral @Llave=?, @Valor=?",
        "ManejaZeta", original,
    )
    connection.commit()
    print(f"SP_Bridge_ConfiguracionGeneral: rowcount={rc} restored OK")


def catalog_required(cursor):
    required = [
        "SP_Lic_AuthenticateCloud",
        "SP_Shift_OpenShifts",
        "SP_Inv_Lines",
        "SP_Bridge_IdentificadorAutomotor",
        "SP_Bridge_FacturasTurno",
        "SP_Bridge_ConfiguracionGeneral",
        "SP_ArticuloPrecioProgramado",
        "SP_ClientePlacaOffline",
        "SP_Predespacho",
    ]
    missing = []
    for name in required:
        cursor.execute(
            "SELECT 1 FROM sys.procedures WHERE name = ?", name,
        )
        if cursor.fetchone() is None:
            missing.append(name)
    if missing:
        raise RuntimeError(f"Procedimientos faltantes: {missing}")
    print(f"catalog required OK ({len(required)})")


def run(connect):
    with closing(connect()) as connection:
        connection.autocommit = False
        connection.timeout = 60
        with closing(connection.cursor()) as cursor:
            catalog_required(cursor)
            smoke_reads(cursor)
            smoke_shift_open(cursor)
            smoke_prices_bridge(cursor)
            smoke_turno_resumen(cursor)
            smoke_facturas_turno(cursor)
            recoverable_writes(cursor, connection)
    print("verify_license_shift_invoice_bridge_demo: ALL OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_tls_options(parser)
    args = parser.parse_args()
    user, password = require()
    verify = not accept_exception(args)

    def connect():
        return odbc_connect(18, user, password, None, verify=verify)

    try:
        run(connect)
    except Exception as exc:
        if category(exc) == TLS_FAILURE:
            raise SystemExit(f"Fallo TLS DEMO: {exc}") from exc
        raise


if __name__ == "__main__":
    main()
