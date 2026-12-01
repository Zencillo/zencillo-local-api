"""Equivalencia recuperable DEMO: UpdateInventory (float) y SaleXml varchar(8000)."""
from __future__ import annotations

import argparse
from contextlib import closing

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require

ORIG_INV = """
UPDATE AEP SET saldo = ISNULL(AEP.saldo, 0) - ?
FROM dbo.articuloexistencia_pv AEP
WHERE AEP.idarticulo = ? AND AEP.idpuntoventa = ?
  AND ? IS NOT NULL AND ? IS NOT NULL AND ? IS NOT NULL AND ? IS NOT NULL;
"""

ORIG_XML = """
UPDATE P SET XMLFacturacion = ?, XMLFidelizacion = ?, XMLConsolidacion = ?,
    IdFactura = COALESCE(CAST(? AS int), IdFactura)
FROM dbo.ControlProcesosPorVenta AS P
WHERE P.IdVenta = ? AND P.Isla = ? AND P.IdCentroVenta = ?
    AND EXISTS (SELECT 1 FROM dbo.ConfiguracionInicial AS C
                WHERE C.CodigoIsla = P.Isla AND C.IdCentroVenta = P.IdCentroVenta AND C.IdCompania = ?);
"""


def run(connect):
    with closing(connect()) as conn:
        conn.autocommit = False
        conn.timeout = 60
        with closing(conn.cursor()) as cur:
            # --- UpdateInventory ---
            cur.execute(
                """
                SELECT TOP 1 idarticulo, idpuntoventa, saldo
                FROM dbo.articuloexistencia_pv WITH (UPDLOCK, ROWLOCK)
                """
            )
            row = cur.fetchone()
            if not row:
                raise RuntimeError("No hay filas en articuloexistencia_pv para prueba")
            id_art, id_pv, saldo0 = int(row[0]), int(row[1]), int(row[2])
            station = (1, 1, 1, 1)  # sentinels non-null

            # Verificar tipo instalado
            cur.execute(
                """
                SELECT TYPE_NAME(user_type_id)
                FROM sys.parameters
                WHERE object_id = OBJECT_ID('dbo.SP_Inv_UpdateInventory') AND name = '@p1'
                """
            )
            typ = cur.fetchone()[0].lower()
            assert typ == "float", f"SP @p1 debe ser float, got {typ}"
            print(f"UpdateInventory @p1 type={typ} OK")

            for qty in (1, 1.5, -0.25, 0.0):
                # baseline original
                cur.execute(
                    "UPDATE dbo.articuloexistencia_pv SET saldo = ? WHERE idarticulo=? AND idpuntoventa=?",
                    saldo0, id_art, id_pv,
                )
                cur.execute(ORIG_INV, qty, id_art, id_pv, *station)
                cur.execute(
                    "SELECT saldo FROM dbo.articuloexistencia_pv WHERE idarticulo=? AND idpuntoventa=?",
                    id_art, id_pv,
                )
                saldo_orig = cur.fetchone()[0]

                # SP
                cur.execute(
                    "UPDATE dbo.articuloexistencia_pv SET saldo = ? WHERE idarticulo=? AND idpuntoventa=?",
                    saldo0, id_art, id_pv,
                )
                cur.execute(
                    """
                    EXEC dbo.SP_Inv_UpdateInventory
                      @p1=?, @p2=?, @p3=?, @p4=?, @p5=?, @p6=?, @p7=?
                    """,
                    qty, id_art, id_pv, *station,
                )
                cur.execute(
                    "SELECT saldo FROM dbo.articuloexistencia_pv WHERE idarticulo=? AND idpuntoventa=?",
                    id_art, id_pv,
                )
                saldo_sp = cur.fetchone()[0]
                assert saldo_orig == saldo_sp, (qty, saldo_orig, saldo_sp, saldo0)
                print(f"UpdateInventory qty={qty!r}: orig={saldo_orig} sp={saldo_sp} OK")

            # restaurar
            cur.execute(
                "UPDATE dbo.articuloexistencia_pv SET saldo = ? WHERE idarticulo=? AND idpuntoventa=?",
                saldo0, id_art, id_pv,
            )
            conn.rollback()
            print("UpdateInventory restored+rollback OK")

            # --- SaleXml ---
            cur.execute(
                """
                SELECT TOP 1 P.IdVenta, P.Isla, P.IdCentroVenta, P.XMLFacturacion, C.IdCompania
                FROM dbo.ControlProcesosPorVenta P
                INNER JOIN dbo.ConfiguracionInicial C
                  ON C.CodigoIsla = P.Isla AND C.IdCentroVenta = P.IdCentroVenta
                """
            )
            xr = cur.fetchone()
            if not xr:
                print("SaleXml SKIP (sin ControlProcesosPorVenta)")
            else:
                id_venta, isla, centro, xml0, compania = (
                    int(xr[0]), int(xr[1]), int(xr[2]), xr[3], int(xr[4]),
                )

                def apply_pair(label, v1, v2, v3):
                    # original
                    cur.execute(
                        "UPDATE dbo.ControlProcesosPorVenta SET XMLFacturacion=?, XMLFidelizacion=?, XMLConsolidacion=? "
                        "WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                        xml0, xml0, xml0, id_venta, isla, centro,
                    )
                    cur.execute(ORIG_XML, v1, v2, v3, None, id_venta, isla, centro, compania)
                    cur.execute(
                        "SELECT XMLFacturacion, XMLFidelizacion, XMLConsolidacion, "
                        "LEN(XMLFacturacion), LEN(XMLFidelizacion), LEN(XMLConsolidacion) "
                        "FROM dbo.ControlProcesosPorVenta WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                        id_venta, isla, centro,
                    )
                    orig = cur.fetchone()

                    cur.execute(
                        "UPDATE dbo.ControlProcesosPorVenta SET XMLFacturacion=?, XMLFidelizacion=?, XMLConsolidacion=? "
                        "WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                        xml0, xml0, xml0, id_venta, isla, centro,
                    )
                    cur.execute(
                        """
                        EXEC dbo.SP_Inv_SaleXml
                          @p1=?, @p2=?, @p3=?, @p4=?, @p5=?, @p6=?, @p7=?, @p8=?
                        """,
                        v1, v2, v3, None, id_venta, isla, centro, compania,
                    )
                    cur.execute(
                        "SELECT XMLFacturacion, XMLFidelizacion, XMLConsolidacion, "
                        "LEN(XMLFacturacion), LEN(XMLFidelizacion), LEN(XMLConsolidacion) "
                        "FROM dbo.ControlProcesosPorVenta WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                        id_venta, isla, centro,
                    )
                    spv = cur.fetchone()
                    assert orig == spv, (label, orig, spv)
                    print(f"SaleXml {label}: lens={orig[3:]} OK")

                apply_pair("NULL", None, None, None)
                apply_pair("8000", "A" * 8000, "B" * 8000, "C" * 8000)

                # >8000: con ANSI_WARNINGS, original y SP deben fallar igual (22001 truncate)
                def expect_truncate(label, runner):
                    cur.execute(
                        "UPDATE dbo.ControlProcesosPorVenta SET XMLFacturacion=?, XMLFidelizacion=?, XMLConsolidacion=? "
                        "WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                        xml0, xml0, xml0, id_venta, isla, centro,
                    )
                    try:
                        runner()
                        raise AssertionError(f"{label}: se esperaba truncate 22001")
                    except Exception as exc:
                        msg = str(exc)
                        assert "22001" in msg or "truncated" in msg.lower(), (label, msg)
                        conn.rollback()
                        print(f"SaleXml {label}: truncate/error OK")

                oversized = "X" * 8001
                expect_truncate(
                    "8001-orig",
                    lambda: cur.execute(
                        ORIG_XML,
                        oversized, oversized, oversized, None, id_venta, isla, centro, compania,
                    ),
                )
                expect_truncate(
                    "8001-sp",
                    lambda: cur.execute(
                        """
                        EXEC dbo.SP_Inv_SaleXml
                          @p1=?, @p2=?, @p3=?, @p4=?, @p5=?, @p6=?, @p7=?, @p8=?
                        """,
                        oversized, oversized, oversized, None, id_venta, isla, centro, compania,
                    ),
                )
                # restore baseline in case
                cur.execute(
                    "UPDATE dbo.ControlProcesosPorVenta SET XMLFacturacion=?, XMLFidelizacion=?, XMLConsolidacion=? "
                    "WHERE IdVenta=? AND Isla=? AND IdCentroVenta=?",
                    xml0, xml0, xml0, id_venta, isla, centro,
                )
                conn.rollback()
                print("SaleXml restored+rollback OK")

    print("verify_update_inventory_xml_demo: ALL OK")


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
        raise SystemExit(f"Verificación detenida: {exc}") from exc


if __name__ == "__main__":
    main()
