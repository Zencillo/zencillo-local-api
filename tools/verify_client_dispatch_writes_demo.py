"""Pruebas controladas y revertidas de client/dispatch en DEMO."""
from contextlib import closing

import pyodbc

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import require


def run(connect):
    with closing(connect()) as connection:
        connection.autocommit = False
        connection.timeout = 30
        with closing(connection.cursor()) as cursor:
            company, center, island = cursor.execute(
                "SELECT TOP 1 IdCompania, IdCentroVenta, CodigoIsla FROM ConfiguracionInicial",
            ).fetchone()
            cursor.execute(
                "EXEC dbo.SP_Predespacho @Operacion=N'CANCEL', "
                "@IdPredespachoCliente=?, @IdCompania=?, @IdCentroVenta=?, @Isla=?",
                -1, company, center, island,
            )
            print("cancel_missing rowcount", cursor.rowcount)

            plate = cursor.execute(
                "SELECT TOP 1 Placa FROM ClientePlacaOffLine",
            ).fetchone()[0]
            cursor.execute(
                "EXEC dbo.SP_ClientePlacaOffline @Operacion=N'GUARD', @Placa=?",
                plate,
            )
            print("guard_ok", plate)

            try:
                cursor.execute(
                    "EXEC dbo.SP_Predespacho @Operacion=N'REGISTER', "
                    "@Cara=?, @Island=?, @Company=?, @Center=?, @nCara=?, "
                    "@sIdentificacion=?, @sNombre=?, @xDescuento=?, @bono_premio=?, @sFormaPago=?",
                    999999, island, company, center, 999999, "X", "Y", 0, 0, "EFECTIVO",
                )
                print("register_unexpected_ok")
            except pyodbc.Error:
                print("register_unauthorized_ok")
            connection.rollback()
            print("rolled_back")


def main():
    user, password = require()
    try:
        run(lambda: odbc_connect(18, user, password, None))
    except pyodbc.Error as exc:
        if category(exc) != TLS_FAILURE:
            raise
        run(lambda: odbc_connect(18, user, password, None, verify=False))


if __name__ == "__main__":
    raise SystemExit(main())
