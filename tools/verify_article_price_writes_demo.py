"""Pruebas de escritura recuperables en DEMO para Article/Price (no producción)."""
from contextlib import closing

import pyodbc

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import require

VEHICLE_ID = 2147483001
VEHICLE_NAME = "ZS_API_TEST_VEH"
SUBSIDY_ID = 2147483002


def run(connect):
    with closing(connect()) as connection:
        connection.autocommit = False
        connection.timeout = 30
        with closing(connection.cursor()) as cursor:
            # --- Tipo vehiculo INSERT + cleanup puntual (no usar DELETE ALL del SP) ---
            cursor.execute(
                "DELETE FROM dbo.tipo_vehiculo WHERE idtipovehiculo = ?", VEHICLE_ID,
            )
            cursor.execute(
                "EXEC dbo.SP_TipoVehiculo @Operacion=N'INSERT', @idtipovehiculo=?, @tipovehiculo=?",
                VEHICLE_ID, VEHICLE_NAME,
            )
            insert_rc = cursor.rowcount
            cursor.execute(
                "SELECT tipovehiculo FROM dbo.tipo_vehiculo WHERE idtipovehiculo = ?",
                VEHICLE_ID,
            )
            assert cursor.fetchone()[0] == VEHICLE_NAME
            cursor.execute(
                "DELETE FROM dbo.tipo_vehiculo WHERE idtipovehiculo = ?", VEHICLE_ID,
            )
            delete_rc = cursor.rowcount
            connection.commit()
            print(f"tipo_vehiculo INSERT rowcount={insert_rc} cleanup_delete={delete_rc} OK")

            # --- Subsidio INSERT/UPDATE + cleanup puntual ---
            cursor.execute(
                "DELETE FROM dbo.SubsidioEcuador WHERE IdArticulo = ?", SUBSIDY_ID,
            )
            cursor.execute(
                "EXEC dbo.SP_SubsidioEcuador @Operacion=N'INSERT', "
                "@IdArticulo=?, @SubsidioFactor=?, @Ano=?, @Mes=?",
                SUBSIDY_ID, 1.25, 2099, 1,
            )
            ins = cursor.rowcount
            cursor.execute(
                "EXEC dbo.SP_SubsidioEcuador @Operacion=N'UPDATE', "
                "@SubsidioFactor=?, @Ano=?, @Mes=?, @IdArticulo=?",
                2.5, 2099, 2, SUBSIDY_ID,
            )
            upd = cursor.rowcount
            cursor.execute(
                "SELECT SubsidioFactor, Ano, Mes FROM dbo.SubsidioEcuador WHERE IdArticulo = ?",
                SUBSIDY_ID,
            )
            factor, ano, mes = cursor.fetchone()
            assert float(factor) == 2.5 and ano == 2099 and mes == 2
            cursor.execute(
                "DELETE FROM dbo.SubsidioEcuador WHERE IdArticulo = ?", SUBSIDY_ID,
            )
            connection.commit()
            print(f"subsidio INSERT rowcount={ins} UPDATE rowcount={upd} restored OK")

            # --- Precio manguera UPDATE + restore ---
            cursor.execute(
                "SELECT TOP 1 IdManguera, Precio FROM dbo.MangueraTanque ORDER BY IdManguera",
            )
            hose = cursor.fetchone()
            if hose is None:
                print("manguera: SKIP (sin filas)")
            else:
                hose_id, original = hose[0], hose[1]
                probe = "9.99" if original != "9.99" else "8.88"
                cursor.execute(
                    "EXEC dbo.SP_MangueraTanque @Operacion=N'UPDATE_PRECIO', @Precio=?, @IdManguera=?",
                    probe, hose_id,
                )
                upd_rc = cursor.rowcount
                cursor.execute(
                    "SELECT Precio FROM dbo.MangueraTanque WHERE IdManguera = ?", hose_id,
                )
                assert str(cursor.fetchone()[0]) == probe
                cursor.execute(
                    "EXEC dbo.SP_MangueraTanque @Operacion=N'UPDATE_PRECIO', @Precio=?, @IdManguera=?",
                    original, hose_id,
                )
                restore_rc = cursor.rowcount
                cursor.execute(
                    "SELECT Precio FROM dbo.MangueraTanque WHERE IdManguera = ?", hose_id,
                )
                assert cursor.fetchone()[0] == original
                connection.commit()
                print(
                    f"manguera Id={hose_id} UPDATE rowcount={upd_rc} "
                    f"restore_rowcount={restore_rc} OK original={original!r}"
                )

            # --- Precio programado UPDATE + restore ---
            cursor.execute(
                "SELECT TOP 1 IdArticuloPrecioProgramado, CodigoIsla, CodigoManguera, "
                "Precio1, Precio2, Precio3, Precio4, Fecha, HoraInicio, HoraFin, Aplicado "
                "FROM dbo.ArticuloPrecioProgramado",
            )
            scheduled = cursor.fetchone()
            if scheduled is None:
                print("precio_programado: SKIP (sin filas)")
                return
            (
                sid, isla, mang, p1, p2, p3, p4, fecha, hi, hf, aplicado,
            ) = scheduled
            cursor.execute(
                "SELECT TOP 1 IdCompania, IdCentroVenta, CodigoIsla FROM dbo.ConfiguracionInicial "
                "WHERE CodigoIsla = ?",
                isla,
            )
            scope = cursor.fetchone()
            if scope is None:
                print("precio_programado: SKIP (sin ConfiguracionInicial para isla)")
                return
            company, center, scope_island = scope
            new_p1 = float(p1 or 0) + 0.001
            fecha_texto = fecha.strftime("%Y-%m-%d %H:%M:%S") if fecha is not None else None
            cursor.execute(
                "EXEC dbo.SP_ArticuloPrecioProgramado @Operacion=N'UPDATE', "
                "@CodigoIsla=?, @CodigoManguera=?, @Precio1=?, @Precio2=?, @Precio3=?, @Precio4=?, "
                "@FechaTexto=?, @HoraInicioUpdate=?, @HoraFinUpdate=?, @AplicadoUpdate=?, "
                "@IdArticuloPrecioProgramado=?, @CodigoIslaWhere=?, @IdCompania=?, "
                "@IdCentroVenta=?, @CodigoIslaScope=?",
                isla, mang, new_p1, p2, p3, p4, fecha_texto, hi, hf, aplicado,
                sid, isla, company, center, scope_island,
            )
            sched_upd = cursor.rowcount
            cursor.execute(
                "SELECT Precio1 FROM dbo.ArticuloPrecioProgramado WHERE IdArticuloPrecioProgramado=?",
                sid,
            )
            assert abs(float(cursor.fetchone()[0]) - new_p1) < 0.0001
            cursor.execute(
                "EXEC dbo.SP_ArticuloPrecioProgramado @Operacion=N'UPDATE', "
                "@CodigoIsla=?, @CodigoManguera=?, @Precio1=?, @Precio2=?, @Precio3=?, @Precio4=?, "
                "@FechaTexto=?, @HoraInicioUpdate=?, @HoraFinUpdate=?, @AplicadoUpdate=?, "
                "@IdArticuloPrecioProgramado=?, @CodigoIslaWhere=?, @IdCompania=?, "
                "@IdCentroVenta=?, @CodigoIslaScope=?",
                isla, mang, p1, p2, p3, p4, fecha_texto, hi, hf, aplicado,
                sid, isla, company, center, scope_island,
            )
            sched_restore = cursor.rowcount
            connection.commit()
            print(
                f"precio_programado Id={sid} UPDATE rowcount={sched_upd} "
                f"restore_rowcount={sched_restore} OK"
            )


def main():
    user, password = require()
    try:
        run(lambda: odbc_connect(18, user, password, None))
    except pyodbc.Error as exc:
        if category(exc) != TLS_FAILURE:
            raise
        run(lambda: odbc_connect(18, user, password, None, verify=False))
    print("Escrituras Article/Price verificadas y restauradas")


if __name__ == "__main__":
    raise SystemExit(main())
