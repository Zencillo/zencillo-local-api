"""Comparación de solo lectura: SELECT legado vs EXEC SP (client/dispatch)."""
from contextlib import closing

import pyodbc

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import require


def fetch(cursor, sql, params=()):
    cursor.execute(sql, *params)
    columns = [column[0] for column in cursor.description] if cursor.description else []
    rows = [tuple(row) for row in cursor.fetchall()] if cursor.description else []
    return columns, rows


def compare(cursor, name, legacy, modern, params=()):
    columns_a, rows_a = fetch(cursor, legacy, params)
    columns_b, rows_b = fetch(cursor, modern, params)
    ok = columns_a == columns_b and rows_a == rows_b
    print(f"{name}: OK={ok} rows={len(rows_a)} cols_match={columns_a == columns_b}")
    if not ok:
        if columns_a != columns_b:
            print("  legacy_cols", columns_a)
            print("  modern_cols", columns_b)
        if rows_a != rows_b:
            print("  len", len(rows_a), len(rows_b))
    return ok


def run(connect):
    failed = 0
    with closing(connect()) as connection:
        connection.timeout = 30
        with closing(connection.cursor()) as cursor:
            cursor.execute("SELECT TOP 1 Identificacion FROM ClienteOffLine")
            client = cursor.fetchone()
            key = client[0] if client else "NO-EXISTE"

            if not compare(
                cursor,
                "client_by_id",
                "SELECT c.[Identificacion], c.[NombreCliente], c.[IdGrupoEmpresarial], "
                "c.[GrupoEmpresarial], c.[Telefono], c.[Correo] AS [ClienteCorreo], c.[DigVef], "
                "c.[Verificado], c.[CodTipo], ISNULL(integracion.tipointegracion,0) as tipoIntegracion "
                "FROM [ClienteOffLine] c left join [integracion_cliente] as integracion on "
                "c.Identificacion = integracion.identificacion and integracion.estado = 1 "
                "WHERE c.[Identificacion] = ?",
                "EXEC dbo.SP_ClienteOffline @Operacion = N'GET_BY_ID', @Identificacion = ?",
                (key,),
            ):
                failed += 1

            cursor.execute("SELECT TOP 1 Placa FROM ClientePlacaOffLine")
            plate_row = cursor.fetchone()
            plate = plate_row[0] if plate_row else "NO-PLATE"
            if not compare(
                cursor,
                "client_by_plate",
                "SELECT c.[Identificacion], c.[NombreCliente], c.[IdGrupoEmpresarial], "
                "c.[GrupoEmpresarial], c.[Telefono], c.[Correo] AS ClienteCorreo, c.[DigVef], "
                "c.[Verificado], c.[CodTipo], p.[Placa], ISNULL(integracion.tipointegracion,0) as "
                "tipoIntegracion FROM [ClienteOffLine] c LEFT JOIN [ClientePlacaOffLine] p ON "
                "c.[Identificacion] = p.[Identificacion] left join [integracion_cliente] as "
                "integracion on c.Identificacion = integracion.identificacion and "
                "integracion.estado = 1 WHERE p.[Placa] = ?",
                "EXEC dbo.SP_ClienteOffline @Operacion = N'GET_BY_PLATE', @Placa = ?",
                (plate,),
            ):
                failed += 1

            cursor.execute("SELECT TOP 1 Identificador FROM PlacaIdentificadorOffline")
            tag_row = cursor.fetchone()
            tag = tag_row[0] if tag_row else "NO-TAG"
            if not compare(
                cursor,
                "client_by_tag",
                "SELECT ClientePlacaOffLine.Placa, ClientePlacaOffLine.Identificador, "
                "ClienteOffLine.Identificacion, ClienteOffLine.Correo AS 'ClienteCorreo', "
                "ClienteOffLine.NombreCliente, ClienteOffLine.IdGrupoEmpresarial, "
                "ClienteOffLine.GrupoEmpresarial, ClienteOffLine.Telefono, ClienteOffLine.DigVef, "
                "ISNULL(integracion.tipointegracion,0) as tipoIntegracion FROM "
                "PlacaIdentificadorOffline INNER JOIN ClientePlacaOffLine ON "
                "ClientePlacaOffLine.Placa = PlacaIdentificadorOffline.Placa INNER JOIN "
                "ClienteOffLine ON ClienteOffLine.Identificacion = ClientePlacaOffLine.Identificacion "
                "left join [integracion_cliente] as integracion on ClienteOffLine.Identificacion = "
                "integracion.identificacion and integracion.estado = 1 WHERE "
                "PlacaIdentificadorOffline.Identificador = ?",
                "EXEC dbo.SP_ClienteOffline @Operacion = N'GET_BY_TAG', @Identificador = ?",
                (tag,),
            ):
                failed += 1

            if not compare(
                cursor,
                "credit_contract",
                "SELECT TOP 1 [idcontratocredito], [idcliente], [identificacion], [cliente], "
                "[fechainicio], [fechafin], [descripcion], [numero] FROM [dbo].[contrato_credito] "
                "WITH (NOLOCK) WHERE REPLACE(REPLACE(REPLACE(LTRIM(RTRIM([identificacion])), "
                "'-', ''), ' ', ''), '.', '') = ?",
                "EXEC dbo.SP_ContratoCredito @Identificacion = ?",
                (key,),
            ):
                failed += 1

            if not compare(
                cursor,
                "predespacho_list",
                "SELECT idpredespachocliente, bono_premio, cara, identificacion, nombre, estado, "
                "fechacreacion, fechamodificacion, idturno, ISNULL(descuento, 0) AS descuento "
                "FROM dbo.predespacho_cliente WITH (NOLOCK) WHERE estado = 0 "
                "ORDER BY fechacreacion DESC",
                "EXEC dbo.SP_Predespacho @Operacion = N'LIST'",
            ):
                failed += 1

            cursor.execute("SELECT TOP 1 IdTurno FROM CheckVentasEstacion ORDER BY IdTurno DESC")
            turn_row = cursor.fetchone()
            turn = turn_row[0] if turn_row else 0
            legacy_pending = (
                "SELECT CheckVentasEstacion.IdVentaEstacion, CheckVentasEstacion.FormaPago, "
                "Venta.Fecha, Venta.CodigoCara, Venta.IdentificacionCliente, Venta.NombreCliente, "
                "Venta.ValorVenta, Venta.VolumenVenta, Venta.ValorUnitario, Venta.CodigoManguera, "
                "Venta.Placa FROM dbo.FacturaCliente RIGHT OUTER JOIN dbo.CheckVentasEstacion ON "
                "CheckVentasEstacion.IdVentaEstacion = FacturaCliente.IdVentaEstacion AND "
                "FacturaCliente.IdTurno = CheckVentasEstacion.IdTurno INNER JOIN dbo.Venta ON "
                "Venta.IdTurno = CheckVentasEstacion.IdTurno AND Venta.CodigoVenta = "
                "CheckVentasEstacion.IdVentaEstacion WHERE CheckVentasEstacion.IdTurno = ? AND "
                "CheckVentasEstacion.aplicaBonoPremio = 1 AND FacturaCliente.IdDocumento IS NULL "
                "AND Venta.Estado = 'Finalizada' AND (CAST(? AS INT) IS NULL OR Venta.CodigoCara = ?) "
                "ORDER BY CheckVentasEstacion.IdVentaEstacion DESC"
            )
            if not compare(
                cursor,
                "pending_dispatches",
                legacy_pending,
                "EXEC dbo.SP_PredespachoPendiente @IdTurno = ?, @CaraFiltro = ?, @CaraIgual = ?",
                (turn, None, None),
            ):
                failed += 1

            # LOCK returns same columns/rows as legacy select under UPDLOCK (read compare without write txn)
            if not compare(
                cursor,
                "lock_client",
                "SELECT Identificacion FROM dbo.ClienteOffLine WITH (UPDLOCK, HOLDLOCK) "
                "WHERE Identificacion = ?",
                "EXEC dbo.SP_ClienteOffline @Operacion = N'LOCK', @Identificacion = ?",
                (key,),
            ):
                failed += 1
    return failed


def main():
    user, password = require()
    try:
        failed = run(lambda: odbc_connect(18, user, password, None))
    except pyodbc.Error as exc:
        if category(exc) != TLS_FAILURE:
            raise
        failed = run(lambda: odbc_connect(18, user, password, None, verify=False))
    if failed:
        raise SystemExit(f"Fallaron {failed} comparaciones")
    print("TODAS las comparaciones client/dispatch coinciden")


if __name__ == "__main__":
    raise SystemExit(main())
