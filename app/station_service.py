"""Run the station HTTP API from AUTOMATIZACION.security_zen."""
import argparse
from importlib.metadata import version
import logging
from pathlib import Path
import secrets

import uvicorn

from app.config import Device, Settings
from app.core.security import hash_secret
from app.core.machine_secret import read
from app.main import create_app


def build(config_file: Path):
    root = config_file.parent
    from app.core.security_zen import load_station_profile
    from app.install_station_sql import connection_string
    # HTTP portable: AUTOMATIZACION.security_zen junto al servicio. Lab permite sa + TrustServerCertificate.
    profile = load_station_profile(
        root,
        "1/1/1",
        allow_sa=True,
        trust_server_certificate=True,
    )
    sql_connection = None if profile is None else connection_string(
        profile,
        allow_sa=True,
        trust_server_certificate=True,
    )
    settings = Settings(
        station="local",
        devices={
            "local-http": Device(
                station="local",
                secret_hash=hash_secret(secrets.token_urlsafe(32)),
                operations=frozenset({"*"}),
            ),
            "sql": Device(
                station="local",
                secret_hash=hash_secret(secrets.token_urlsafe(32)),
                operations=frozenset({"*"}),
            ),
        },
        jwt_key=read(root / "jwt.dpapi"),
        connection_string=sql_connection,
        sql_login_required=True,
        sql_login_profile=profile,
        demo_cloud_refresh=True,
    )
    application = create_app(settings, history_dir=root / "log" / "history")
    return application, "0.0.0.0", 8765


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        app, address, port = build(args.config.resolve())
    except Exception as error:
        logging.error(
            "Configuración de estación inválida: %s: %s",
            type(error).__name__,
            error,
        )
        return 1
    if args.check:
        if not app.state.sql_configured:
            logging.error("Perfil SQL de estación no disponible.")
            return 1
        logging.info("Configuración de estación válida. API %s.", version("zencillo-local-api"))
        return 0
    # Error responses and ODBC diagnostics are sanitized by the application.
    uvicorn.run(app, host=address, port=port,
                access_log=False, proxy_headers=False, server_header=False,
                timeout_graceful_shutdown=10)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
