"""Comparación de solo lectura: SELECT legado vs EXEC SP (article/price)."""
from contextlib import closing

import pyodbc

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import require


COMPARISONS = [
    (
        "tipo_vehiculo",
        "SELECT idtipovehiculo, tipovehiculo FROM tipo_vehiculo",
        "EXEC dbo.SP_TipoVehiculo @Operacion = N'LIST'",
        (),
    ),
    (
        "gasto_tipo",
        "SELECT * FROM gasto_tipo WHERE estado = 1",
        "EXEC dbo.SP_GastoTipo @Operacion = N'LIST'",
        (),
    ),
    (
        "rounding",
        "SELECT [Documento], [Posicion], [Descripcion], [AplicaRedondeo], [FactorRedondeo] FROM [ConfiguracionRedondeo]",
        "EXEC dbo.SP_ConfiguracionRedondeo",
        (),
    ),
    (
        "fuels",
        "SELECT [IdCombustible], [IdArticulo], [Color], [Nombre], [CodigoArticulo] FROM [Combustible]",
        "EXEC dbo.SP_Combustible",
        (),
    ),
    (
        "subsidies",
        "SELECT TOP (1000) [IdArticulo], [SubsidioFactor], [Ano], [Mes] FROM SubsidioEcuador",
        "EXEC dbo.SP_SubsidioEcuador @Operacion = N'LIST'",
        (),
    ),
    (
        "hoses",
        "SELECT [IdManguera], [CodigoManguera], [Descripcion], [Grado], "
        "[IdTanque], [Tanque], [IdCombustible], [IdCara], [IdLector], "
        "[IdCentroVentaLectores], [Precio], [CantidadDecimalesPrecio], [NumeroProducto] "
        "FROM [MangueraTanque]",
        "EXEC dbo.SP_MangueraTanque @Operacion = N'LIST'",
        (),
    ),
    (
        "pantera",
        "SELECT IdArticulo, IdTarifaIVA, IdPresentacion, CodigoArticulo, CodigoAlterno, "
        "PrecioAbierto, IncluyeIVA, Articulo, NombreCorto, Precio, Presentacion, "
        "PresentacionUnidades, Porcentaje, CodigoICE, PorcentajeICE, Combustible, Estado, "
        "ImpuestoValorFijo FROM Articulo WITH(NOLOCK) WHERE CodigoArticulo IN ("
        "'PANTERA_PAGO_PINES','PANTERA_PAGO_RECARGAS','PANTERA_PAGO_RECAUDOS',"
        "'PANTERA_PAGO_APUESTAS','PANTERA_PAGO_PAQUETES') ORDER BY CodigoArticulo ASC",
        "EXEC dbo.SP_ArticuloPantera",
        (),
    ),
    (
        "formas_pago",
        "SELECT FP.IdFormaPago, FDP.FormaPago, ISNULL(FP.Codigo, 0) AS Codigo, FDP.Activa, "
        "FP.EnviaDatafono FROM FormasDePagoPOS AS FDP LEFT JOIN FormaPago AS FP ON "
        "REPLACE(REPLACE(FP.Nombre, ' ', ''), '?', 'e') COLLATE Latin1_General_CI_AI = "
        "REPLACE(REPLACE(FDP.FormaPago, ' ', ''), '?', 'e') COLLATE Latin1_General_CI_AI "
        "WHERE FDP.Activa = 1",
        "EXEC dbo.SP_FormaPagoPOS",
        (),
    ),
    (
        "cambio_fp",
        "SELECT isnull(FP.IdFormaPago, CFP.Codigo) AS IdFormaPago, CFP.FormaPago, CFP.Codigo, "
        "CFP.Activa, FP.EnviaDatafono FROM CambioFormaDePagoPOS CFP "
        "LEFT JOIN FormaPago FP ON CFP.Codigo = FP.Codigo",
        "EXEC dbo.SP_CambioFormaPagoPOS",
        (),
    ),
]


def fetch(cursor, sql, params=()):
    cursor.execute(sql, *params)
    columns = [column[0] for column in cursor.description]
    rows = [tuple(row) for row in cursor.fetchall()]
    return columns, rows


def compare(cursor, name, legacy, modern, params):
    columns_a, rows_a = fetch(cursor, legacy, params)
    columns_b, rows_b = fetch(cursor, modern, params)
    ok = columns_a == columns_b and rows_a == rows_b
    print(f"{name}: OK={ok} rows={len(rows_a)} cols_match={columns_a == columns_b}")
    if not ok and columns_a != columns_b:
        print("  legacy_cols", columns_a)
        print("  modern_cols", columns_b)
    return ok


def run(connect):
    failed = 0
    with closing(connect()) as connection:
        connection.timeout = 30
        with closing(connection.cursor()) as cursor:
            for name, legacy, modern, params in COMPARISONS:
                if not compare(cursor, name, legacy, modern, params):
                    failed += 1

            cursor.execute("SELECT TOP 1 CodigoIsla FROM CaraIsla")
            island = cursor.fetchone()[0]
            legacy_faces = (
                "SELECT CaraIsla.IdIsla AS IdIsla, CaraIsla.CodigoIsla AS CodigoIsla, "
                "CaraIsla.IdSurtidor AS IdSurtidor, CaraIsla.CodigoSurtidor AS CodigoSurtidor, "
                "CaraIsla.ModoCara AS ModoCara, CaraIsla.IdCara AS IdCara, "
                "CaraIsla.CodigoCara AS CodigoCara, MangueraTanque.CodigoManguera AS CodigoManguera, "
                "MangueraTanque.IdManguera AS IdManguera, MangueraTanque.IdCombustible AS IdCombustible, "
                "MangueraTanque.Descripcion AS Descripcion, Articulo.IdArticulo AS IdArticulo, "
                "Articulo.Articulo AS Articulo, Combustible.CodigoArticulo AS CodigoArticulo, "
                "MangueraTanque.Precio AS Precio FROM MangueraTanque WITH(NOLOCK), "
                "CaraIsla WITH(NOLOCK), Combustible WITH(NOLOCK), Articulo WITH(NOLOCK) WHERE "
                "MangueraTanque.IdCara = CaraIsla.IdCara AND Combustible.IdCombustible = "
                "MangueraTanque.IdCombustible AND Articulo.CodigoArticulo = Combustible.CodigoArticulo "
                "AND CaraIsla.CodigoIsla = ? ORDER BY CaraIsla.CodigoCara ASC, "
                "MangueraTanque.CodigoManguera ASC"
            )
            if not compare(
                cursor,
                "cara_surtidor",
                legacy_faces,
                "EXEC dbo.SP_CaraSurtidor @CodigoIsla = ?",
                (island,),
            ):
                failed += 1

            legacy_station = (
                "SELECT Articulo.IdArticulo, Articulo.IdTarifaIVA, Articulo.IdPresentacion, "
                "Articulo.CodigoArticulo, Articulo.CodigoAlterno, Articulo.PrecioAbierto, "
                "Articulo.IncluyeIVA, Articulo.Articulo, Articulo.NombreCorto, Articulo.Precio, "
                "Articulo.Presentacion, Articulo.PresentacionUnidades, Articulo.Porcentaje, "
                "Articulo.CodigoICE, Articulo.PorcentajeICE, Articulo.Combustible, Articulo.Estado, "
                "Articulo.ImpuestoValorFijo, CASE WHEN E.IdArticulo IS NULL THEN 0 ELSE 1 END AS "
                "ExisteRegistro, ISNULL(E.Saldo, 0) AS Existencia FROM Articulo WITH(NOLOCK) "
                "LEFT JOIN articuloexistencia_pv E ON Articulo.IdArticulo = E.IdArticulo AND "
                "E.idPuntoVenta = ? WHERE Articulo.Articulo = Articulo.Articulo AND "
                "Articulo.CodigoArticulo = Articulo.CodigoArticulo AND "
                "ISNULL(Articulo.Combustible, 0) = ? AND Articulo.Estado = Articulo.Estado "
                "ORDER BY Articulo.CodigoArticulo ASC"
            )
            if not compare(
                cursor,
                "station_articles",
                legacy_station,
                "EXEC dbo.SP_ArticuloEstacion @idPuntoVenta = ?, @isCombustible = ?",
                (0, 0),
            ):
                failed += 1

            legacy_manual = (
                "SELECT AP.IdArticuloPrecioProgramadoManual, AP.IdentificacionEmpleado, AP.CodigoIsla, "
                "AP.IdManguera, AP.CodigoManguera, AP.Precio, AP.FechaEnviado, AP.Aplicado, C.Nombre "
                "FROM ArticuloPrecioProgramadoManual AS AP "
                "INNER JOIN MangueraTanque AS MT ON MT.IdManguera = AP.IdManguera "
                "INNER JOIN Combustible AS C ON C.IdCombustible = MT.IdCombustible "
                "WHERE AP.CodigoIsla = ?"
            )
            if not compare(
                cursor,
                "manual_prices",
                legacy_manual,
                "EXEC dbo.SP_ArticuloPrecioProgramadoManual @Operacion = N'LIST', @CodigoIsla = ?",
                (island,),
            ):
                failed += 1

            cursor.execute(
                "EXEC dbo.SP_CombustiblePorCara"
            )
            print("fuels_by_face: rows", len(cursor.fetchall()), "cols", [c[0] for c in cursor.description])
            cursor.execute(
                "EXEC dbo.SP_CaraIsla @IsMultiIsla=?, @IdIsla=?, @NumeroCapturadorFiltro=?, "
                "@NumeroCapturadorIgual=?",
                1, 0, 0, 0,
            )
            print("faces: rows", len(cursor.fetchall()))
            cursor.execute(
                "EXEC dbo.SP_MangueraPorArticulo @Filtrar=?, @IdArticulo=?, @CodigoIsla=?",
                0, None, None,
            )
            print("hoses_by_article: rows", len(cursor.fetchall()))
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
    print("TODAS las comparaciones de lectura coinciden")


if __name__ == "__main__":
    raise SystemExit(main())
