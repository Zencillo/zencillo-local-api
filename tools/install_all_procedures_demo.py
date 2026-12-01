"""Instala todos los SP nuevos desde sql/procedures en DEMO (manual; no autodeploy).

Fuente de verdad: archivos individuales .sql bajo sql/procedures/.
No genera ni usa ningún SQL consolidado.
"""
from __future__ import annotations

import argparse
import re
from contextlib import closing
from pathlib import Path

from tools.compare_sql_clients import TLS_FAILURE, category, odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require
from app.core.procedure_installer import procedure_files, sql_batches

ROOT = Path(__file__).resolve().parents[1]
PROC_ROOT = ROOT / "sql" / "procedures"

# Orden de dependencias entre módulos (reutilizados primero; Bridge al final).
PROC_NAME = re.compile(
    r"CREATE\s+OR\s+ALTER\s+PROCEDURE\s+(?:dbo\.)?(\w+)",
    re.IGNORECASE,
)
def expected_names(files: list[Path]) -> set[str]:
    names: set[str] = set()
    for path in files:
        match = PROC_NAME.search(path.read_text(encoding="utf-8"))
        if not match:
            raise RuntimeError(f"No se encontro CREATE OR ALTER en {path}")
        names.add(match.group(1))
    return names


def install(cursor, files: list[Path]) -> list[str]:
    executed: list[str] = []
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        body = path.read_text(encoding="utf-8").strip()
        if not body:
            raise RuntimeError(f"SP vacio: {rel}")
        batches = sql_batches(body) or [body]
        try:
            for batch in batches:
                cursor.execute(batch)
        except Exception as exc:
            raise RuntimeError(f"Error instalando {rel}: {exc}") from exc
        executed.append(rel)
        print(f"OK {rel}")
    return executed


def verify_catalog(cursor, expected: set[str]) -> None:
    cursor.execute("SELECT name FROM sys.procedures WHERE name LIKE N'SP[_]%'")
    present = {row[0] for row in cursor.fetchall()}
    missing = sorted(expected - present)
    if missing:
        raise RuntimeError(f"Faltan procedimientos en DEMO: {missing[:20]}")
    print(f"catalog OK present={len(expected & present)} expected={len(expected)}")


def verify_encryption(cursor, expected: set[str]) -> None:
    """WITH ENCRYPTION: OBJECT_DEFINITION debe ser NULL para todos los SP nuevos."""
    cleartext: list[str] = []
    for name in sorted(expected):
        cursor.execute("SELECT OBJECT_DEFINITION(OBJECT_ID(?))", f"dbo.{name}")
        row = cursor.fetchone()
        definition = row[0] if row else None
        if definition is not None:
            cleartext.append(name)
    if cleartext:
        raise RuntimeError(
            "OBJECT_DEFINITION visible (falta WITH ENCRYPTION): "
            + ", ".join(cleartext[:20])
        )
    print(f"encryption OK OBJECT_DEFINITION NULL for {len(expected)} procedures")


def run(connect, *, modules: list[str] | None = None):
    files = procedure_files(modules=modules)
    if not files:
        raise RuntimeError(f"No se encontraron .sql en {PROC_ROOT}")
    names = expected_names(files)
    with closing(connect()) as connection:
        connection.autocommit = True
        connection.timeout = 60
        with closing(connection.cursor()) as cursor:
            executed = install(cursor, files)
            verify_catalog(cursor, names)
            verify_encryption(cursor, names)
    print(f"Installed {len(executed)} procedures on DEMO (single connection)")
    return executed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_tls_options(parser)
    parser.add_argument(
        "--modules",
        nargs="+",
        choices=["article", "price", "client", "dispatch", "license", "shift", "invoice", "bridge"],
        help="Limita la instalacion a estos modulos (por defecto todos).",
    )
    parser.add_argument(
        "--confirm-demo-install",
        action="store_true",
        help="Confirma instalacion explicita en DEMO.",
    )
    args = parser.parse_args()
    if not args.confirm_demo_install:
        raise SystemExit("Requiere --confirm-demo-install para instalar en DEMO.")
    user, password = require()
    verify = not accept_exception(args)

    def connect():
        return odbc_connect(18, user, password, None, verify=verify)

    try:
        run(connect, modules=args.modules)
    except Exception as exc:
        kind = category(exc)
        if kind == TLS_FAILURE:
            raise SystemExit(f"Fallo TLS DEMO: {exc}") from exc
        raise SystemExit(f"Instalacion detenida: {exc}") from exc


if __name__ == "__main__":
    main()
