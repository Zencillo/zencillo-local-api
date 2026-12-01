"""Migraciones SQL de estación con la misma versión de Capturador."""
from __future__ import annotations

import logging
import re
from dataclasses import asdict, dataclass
from pathlib import Path

import pyodbc
from pydantic import Field, StrictInt

from app.core.database import odbc_failure, safe_odbc_detail
from app.errors import ApiError
from app.schemas import StrictModel


logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
MIGRATION_ROOT = ROOT / "app" / "migrations" / "sql"
PROCEDURE_ROOT = ROOT / "sql" / "procedures"
MODULE_ORDER = (
    "article", "price", "client", "dispatch", "license", "shift", "invoice", "bridge",
)
VERSION_KEY = "SQL_MANAG_VERSION_CONFIG_PRO"
# Versión compartida con Capturador. La 308 identifica el paquete de
# procedimientos Local API incluido; no añade otro asset SQL de Capturador.
BUNDLE_SQL_VERSION = 308
MIGRATION_FILES = (
    "00_SP_EJECUTAR_MIGRACIONES_BATCH.sql", "01_Estructura_Parte_1.sql",
    "02_Estructura_Parte_2.sql", "03_Estructura_Parte_3.sql",
    "04_Estructura_Parte_4.sql", "04B_Migracion_gasto_tipo_REVISAR.sql",
    "04C_Configuracion_SIMULAR_REVERSO.sql", "04D_FacturaCliente_AplicaSorteo.sql",
    "05_Eliminaciones_Previas.sql", "06_SP_spValidApplyDiscount.sql",
    "07_SP_spFindDiscountByItem.sql", "08_SP_spSearchDiscountByRom.sql",
    "09_SP_spEvaluateDiscount.sql", "10_SP_FacturacionRDComplete.sql",
    "11_SP_spInvoiceGTM.sql", "12_SP_InvoiceFast.sql",
    "13_SP_InvoiceFastConversion.sql", "14_SP_spAddLogAuditoriaContingencia.sql",
    "15_SP_spObtenerNumeroFactura.sql", "16_SP_spCashBack.sql",
    "17_SP_GetCashBack.sql", "18_SP_halla_consecutivo_venta.sql",
    "19_SP_halla_consecutivo_venta_pro.sql", "20_SP_halla_consecutivo_venta_pro_v2.sql",
    "21_SP_actualizarFacturaClienteYFormasPagoTest.sql",
    "22_SP_actualizarAcumuladoraFormaPago.sql", "23_SP_spUpsertResolucion.sql",
    "24_SP_sp_GuardarTurnoDetallePorCodigoManguera.sql",
    "25_SP_sp_GuardarTurnoDetalleLecturaInicial.sql",
    "26_SP_sp_GuardarTurnoDetalleLecturaFinal.sql", "27_SP_Upsert_ClienteOffLine.sql",
    "28_SP_usp_Upsert_ClienteOffLine_y_Placa.sql",
    "29_SP_InsertarFormaPagoSiNoExiste.sql",
    "30_SP_sp_InsertarActualizarConfigCapturador.sql",
    "31_SP_ActualizarDatosFacturaYCliente.sql", "32_SP_sp_ValorCanjeUltimaVenta.sql",
    "33_SP_sp_InsertarActaEntrega.sql", "34_SP_sp_InsertarPredespacho.sql",
    "35_SP_sp_UpsertClienteOffLine.sql", "36_SP_sp_UpsertClientePlacaOffLine.sql",
    "37_SP_sp_InsertarActualizarConfigCapturador_LlaveValorXML.sql",
    "38_SP_sp_GuardarConfiguracionMediaNet.sql",
    "39_SP_EJECUTAR_QUERIES_BATCH.sql", "40_SP_GET_FACTURAS_CLIENTE_COMPLETE.sql",
    "41_SP_sp_InsertarFormaPagoDetalle.sql",
    "42_SP_sp_ActualizarAcumuladoraFormaPagoBatch.sql",
    "43_SP_sp_CambiarFormaPagoFacturaCompleto.sql",
    "46_SP_drop_CambioFormaPagoMultiple.sql", "47_SP_spCashBack_IdCashBack.sql",
    "48_SP_GetCashBack_Numero.sql", "49_SP_GetCashBack_IdCashBack.sql",
    "50_SP_sp_InsertarFormaPagoDetalleOtros.sql", "51_Configuracion_USA_PORTAL_SDK.sql",
    "52_Configuracion_USA_OPS.sql", "53_InvoiceFastLog.sql",
)
NAME = re.compile(r"CREATE\s+OR\s+ALTER\s+PROCEDURE\s+(?:dbo\.)?(\w+)", re.I)
GO = re.compile(r"^\s*GO\s*;?\s*(?:--.*)?$", re.I | re.M)
SQL_STARTERS = r"(?:CREATE|ALTER|DROP|SET|DECLARE|IF|INSERT|UPDATE|DELETE|EXEC|EXECUTE|WITH|USE|TRUNCATE|MERGE|BEGIN|COMMIT|ROLLBACK)"


class ProcedureInstallError(RuntimeError):
    """The API cannot serve until its SQL migration bundle is available."""


class MigrationVersion(StrictModel):
    version: StrictInt = Field(ge=1)


@dataclass(frozen=True)
class MigrationResult:
    previousVersion: int
    targetVersion: int
    updated: bool
    executedFiles: int

    def to_json(self) -> dict:
        return asdict(self)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig").strip()
    except OSError as error:
        raise ProcedureInstallError("El backend no dispone de las migraciones SQL requeridas.") from error


def migration_files() -> list[Path]:
    files = [MIGRATION_ROOT / name for name in MIGRATION_FILES]
    if not MIGRATION_ROOT.is_dir() or any(not path.is_file() for path in files):
        raise ProcedureInstallError("El backend debe actualizarse: faltan migraciones SQL.")
    return files


def procedure_files() -> list[Path]:
    if not PROCEDURE_ROOT.is_dir():
        raise ProcedureInstallError("El backend debe actualizarse: faltan procedimientos SQL.")
    files: list[Path] = []
    known = set(MODULE_ORDER)
    for module in MODULE_ORDER:
        folder = PROCEDURE_ROOT / module
        if folder.is_dir():
            files.extend(sorted(folder.rglob("*.sql")))
    files.extend(sorted(
        path for path in PROCEDURE_ROOT.rglob("*.sql")
        if path.relative_to(PROCEDURE_ROOT).parts[0] not in known
    ))
    if not files:
        raise ProcedureInstallError("El backend debe actualizarse: faltan procedimientos SQL.")
    return files


def sql_batches(source: str) -> list[str]:
    clean = source.replace("\r\n", "\n").replace("\r", "\n")
    clean = re.sub(rf"^([ \t]*)GO[ \t]*;?[ \t]+(?={SQL_STARTERS}\b)", r"\1GO\n", clean, flags=re.I | re.M)
    clean = re.sub(rf"^([^\n]*?\S)[ \t]+GO[ \t]*;?[ \t]+(?={SQL_STARTERS}\b)", r"\1\nGO\n", clean, flags=re.I | re.M)
    clean = re.sub(r"^([^\n]*?\S)[ \t]+GO[ \t]*;?[ \t]*$", r"\1\nGO", clean, flags=re.I | re.M)
    return [batch.strip() for batch in GO.split(clean) if batch.strip()]


def _database_version(cursor) -> int:
    cursor.execute(
        """
IF OBJECT_ID(N'dbo.ConfiguracionCapturador', N'U') IS NULL
    SELECT CAST(0 AS int) AS VersionSql;
ELSE
    SELECT ISNULL((
        SELECT TOP 1
            CASE
                WHEN LTRIM(RTRIM(CONVERT(varchar(50), Valor))) <> ''
                 AND LTRIM(RTRIM(CONVERT(varchar(50), Valor))) NOT LIKE '%[^0-9]%'
                THEN CONVERT(int, LTRIM(RTRIM(CONVERT(varchar(50), Valor))))
                ELSE 0
            END
        FROM dbo.ConfiguracionCapturador
        WHERE Llave = ?
    ), 0) AS VersionSql;
""",
        VERSION_KEY,
    )
    row = cursor.fetchone()
    return int(row[0]) if row is not None and row[0] is not None else 0


def _lock(cursor, timeout: int) -> None:
    cursor.execute(
        """
DECLARE @result int;
EXEC @result = sys.sp_getapplock @Resource = N'ZencilloLocalApi.SqlMigrations',
    @LockMode = N'Exclusive', @LockOwner = N'Transaction', @LockTimeout = ?;
SELECT @result;
""",
        timeout * 1000,
    )
    row = cursor.fetchone()
    if row is None or int(row[0]) < 0:
        raise ProcedureInstallError("Hay otra migración SQL en curso.")


def _update_version(cursor, version: int) -> None:
    cursor.execute(
        """
IF EXISTS (SELECT 1 FROM dbo.ConfiguracionCapturador WHERE Llave = ?)
    UPDATE dbo.ConfiguracionCapturador SET Valor = ? WHERE Llave = ?;
ELSE
    INSERT INTO dbo.ConfiguracionCapturador (Llave, Valor) VALUES (?, ?);
""",
        VERSION_KEY, str(version), VERSION_KEY, VERSION_KEY, str(version),
    )


def validate_migrations(*, connect, connection_string: str, timeout: int,
                        target_version: int) -> MigrationResult:
    """Validate the version received from Capturador and migrate if required."""
    connection = None
    cursor = None
    current = "-"
    try:
        connection = connect(connection_string, timeout=timeout, autocommit=False)
        connection.timeout = timeout
        cursor = connection.cursor()
        _lock(cursor, timeout)
        database_version = _database_version(cursor)
        if target_version <= database_version:
            connection.rollback()
            return MigrationResult(database_version, target_version, False, 0)
        if target_version != BUNDLE_SQL_VERSION:
            raise ProcedureInstallError("El backend debe actualizarse: no dispone de esa versión SQL.")

        scripts = migration_files()
        procedures = procedure_files()
        for path in [*scripts, *procedures]:
            current = path.name
            source = _read(path)
            if path in procedures and (NAME.search(source) is None or "WITH ENCRYPTION" not in source.upper()):
                raise ProcedureInstallError(f"Procedimiento inválido: {path.name}")
            for batch in sql_batches(source):
                cursor.execute(batch)
        _update_version(cursor, target_version)
        connection.commit()
        logger.info("SQL migrations applied previous_version=%d target_version=%d", database_version, target_version)
        return MigrationResult(database_version, target_version, True, len(scripts) + len(procedures))
    except ProcedureInstallError:
        if connection is not None:
            connection.rollback()
        raise
    except Exception as error:
        if connection is not None:
            connection.rollback()
        if isinstance(error, pyodbc.Error):
            state, category, native = odbc_failure(error)
            detail = safe_odbc_detail(error)
            reason = f"SQLSTATE {state}, código {native}, {detail}".strip().rstrip(",")
            logger.error(
                "SQL migration failed script=%s sqlstate=%s category=%s native=%s detail=%s",
                current, state, category, native, detail,
            )
        else:
            reason = f"Error: {type(error).__name__}"
            logger.error("SQL migration failed script=%s error=%s", current, type(error).__name__)
        raise ProcedureInstallError(
            f"No se pudo aplicar {current}. {reason}."
        ) from error
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


def migration_operation(*, connect, connection_string: str, timeout: int):
    def validate_sql_migrations(version: int):
        try:
            return validate_migrations(
                connect=connect,
                connection_string=connection_string,
                timeout=timeout,
                target_version=version,
            ).to_json()
        except ProcedureInstallError as error:
            raise ApiError(
                503, "SQL_MIGRATION_FAILED", str(error),
                log_detail={"migration": str(error)},
            ) from None

    return {"ValidateSqlMigrations": (MigrationVersion, validate_sql_migrations)}
