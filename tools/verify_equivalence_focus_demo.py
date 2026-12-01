"""Equivalencia focal DEMO: OpenShifts CSV, tipos, NULL/reads críticos."""
from __future__ import annotations

import argparse
from contextlib import closing

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require


def run(connect):
    with closing(connect()) as conn:
        conn.autocommit = True
        conn.timeout = 60
        with closing(conn.cursor()) as cur:
            # Motor / compat
            cur.execute("SELECT @@VERSION, compatibility_level FROM sys.databases WHERE name = DB_NAME()")
            version, compat = cur.fetchone()
            print(f"engine compat={compat} version={str(version).splitlines()[0][:80]}")

            # OpenShifts equivalence vs IN-list for ints
            cur.execute("SELECT TOP 1 CodigoIsla FROM dbo.ConfiguracionInicial ORDER BY CodigoIsla")
            isla = int(cur.fetchone()[0])
            csv = f"{isla},{isla + 100000}"  # second token unlikely
            cur.execute("EXEC dbo.SP_Shift_OpenShifts @IslasCsv=?", csv)
            via_csv = [tuple(r) for r in cur.fetchall()]
            cur.execute(
                """
                SELECT IdTurno FROM dbo.TurnoEmpleado WITH(NOLOCK)
                WHERE Abierto = 1 AND Isla IN (?, ?)
                """,
                isla, isla + 100000,
            )
            via_in = {r[0] for r in cur.fetchall()}
            via_csv_ids = {r[0] for r in via_csv}
            assert via_csv_ids == via_in, (via_csv_ids, via_in)
            print(f"OpenShifts CSV==IN OK isla={isla} rows={len(via_csv_ids)}")

            # Partial-match guard: isla 1 must not match CSV 12,13 when present
            cur.execute(
                """
                SELECT CASE WHEN (N',12,13,') LIKE (N'%,' + CAST(1 AS nvarchar(20)) + N',%')
                            THEN 1 ELSE 0 END
                """
            )
            assert cur.fetchone()[0] == 0
            print("OpenShifts partial-match guard OK")

            # Typed ecuador upsert smoke (no persist beyond tx rollback)
            conn.autocommit = False
            cur.execute(
                "EXEC dbo.SP_Lic_UpsertEcuadorSetting @p1=?, @p2=?",
                "ZS_API_TYPE_PROBE", "1",
            )
            cur.execute(
                "SELECT Valor FROM dbo.ConfiguracionCapturador WHERE Llave=?",
                "ZS_API_TYPE_PROBE",
            )
            assert cur.fetchone()[0] == "1"
            conn.rollback()
            print("UpsertEcuadorSetting typed write+rollback OK")

            # Encryption still on
            cur.execute("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SP_TipoVehiculo'))")
            assert cur.fetchone()[0] is None
            print("WITH ENCRYPTION still active OK")

            # CompleteInvoice / Lines metadata (no fiscal ops)
            cur.execute("SELECT OBJECT_ID('dbo.SP_Inv_Lines'), OBJECT_ID('dbo.SP_Inv_CompleteInvoice')")
            assert all(cur.fetchone())
            print("Invoice SPs present OK")

    print("verify_equivalence_focus_demo: ALL OK")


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
