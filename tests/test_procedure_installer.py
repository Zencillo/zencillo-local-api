from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.config import Device, Settings
from app.core import procedure_installer as installer
from app.core.security import hash_secret
from app.main import create_app


def _proc(name: str) -> str:
    return f"CREATE OR ALTER PROCEDURE dbo.{name}\nWITH ENCRYPTION\nAS\nSELECT 1;\n"


def _files(tmp_path, monkeypatch):
    migrations = tmp_path / "migrations"
    procedures = tmp_path / "procedures" / "article"
    migrations.mkdir(parents=True)
    procedures.mkdir(parents=True)
    (migrations / "00.sql").write_text("SELECT 1;", encoding="utf-8")
    (procedures / "one.sql").write_text(_proc("SP_One"), encoding="utf-8")
    monkeypatch.setattr(installer, "MIGRATION_ROOT", migrations)
    monkeypatch.setattr(installer, "PROCEDURE_ROOT", tmp_path / "procedures")
    monkeypatch.setattr(installer, "MIGRATION_FILES", ("00.sql",))
    monkeypatch.setattr(installer, "MODULE_ORDER", ("article",))


def _connection(version: int):
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.fetchone.side_effect = [(0,), (version,)]
    return connection, cursor


def test_lower_version_runs_all_scripts_then_updates_shared_version(tmp_path, monkeypatch):
    _files(tmp_path, monkeypatch)
    connection, cursor = _connection(installer.BUNDLE_SQL_VERSION - 1)

    result = installer.validate_migrations(
        connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
        target_version=installer.BUNDLE_SQL_VERSION,
    )
    assert result.updated and result.executedFiles == 2
    statements = [call.args[0] for call in cursor.execute.call_args_list]
    assert "SELECT 1;" in statements
    assert any("CREATE OR ALTER PROCEDURE dbo.SP_One" in sql for sql in statements)
    assert any("UPDATE dbo.ConfiguracionCapturador" in sql for sql in statements)
    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()

@pytest.mark.parametrize("version", [installer.BUNDLE_SQL_VERSION, installer.BUNDLE_SQL_VERSION + 1])
def test_current_or_newer_version_skips_all_scripts(tmp_path, monkeypatch, version):
    _files(tmp_path, monkeypatch)
    connection, cursor = _connection(version)

    result = installer.validate_migrations(
        connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
        target_version=installer.BUNDLE_SQL_VERSION,
    )
    assert not result.updated and result.executedFiles == 0
    statements = [call.args[0] for call in cursor.execute.call_args_list]
    assert not any("CREATE OR ALTER" in sql or sql == "SELECT 1;" for sql in statements)
    connection.commit.assert_not_called()
    connection.rollback.assert_called_once()


def test_migration_failure_rolls_back_and_does_not_update_version(tmp_path, monkeypatch):
    _files(tmp_path, monkeypatch)
    connection, cursor = _connection(installer.BUNDLE_SQL_VERSION - 1)

    def fail(sql, *_):
        if "CREATE OR ALTER PROCEDURE dbo.SP_One" in sql:
            raise RuntimeError("ddl denied")

    cursor.execute.side_effect = fail
    with pytest.raises(installer.ProcedureInstallError):
        installer.validate_migrations(
            connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
            target_version=installer.BUNDLE_SQL_VERSION,
        )
    connection.rollback.assert_called_once()
    assert not any("UPDATE dbo.ConfiguracionCapturador" in call.args[0]
                   for call in cursor.execute.call_args_list)


def test_migration_odbc_failure_reports_safe_native_detail(tmp_path, monkeypatch):
    _files(tmp_path, monkeypatch)
    connection, cursor = _connection(installer.BUNDLE_SQL_VERSION - 1)

    def fail(sql, *_):
        if "CREATE OR ALTER PROCEDURE dbo.SP_One" in sql:
            raise installer.pyodbc.ProgrammingError(
                "42000", "Incorrect syntax near 'Process'. (156) (SQLExecDirectW)"
            )

    cursor.execute.side_effect = fail
    with pytest.raises(installer.ProcedureInstallError) as captured:
        installer.validate_migrations(
            connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
            target_version=installer.BUNDLE_SQL_VERSION,
        )

    message = str(captured.value)
    assert "one.sql" in message
    assert "SQLSTATE 42000" in message
    assert "Incorrect syntax near 'Process'" in message
    connection.rollback.assert_called_once()


def test_missing_capturador_script_requires_backend_update(tmp_path, monkeypatch):
    _files(tmp_path, monkeypatch)
    monkeypatch.setattr(installer, "MIGRATION_FILES", ("absent.sql",))
    connection, _ = _connection(installer.BUNDLE_SQL_VERSION - 1)

    with pytest.raises(installer.ProcedureInstallError, match="backend debe actualizarse"):
        installer.validate_migrations(
            connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
            target_version=installer.BUNDLE_SQL_VERSION,
        )
    connection.rollback.assert_called_once()


def test_backend_rejects_requested_version_not_included(tmp_path, monkeypatch):
    _files(tmp_path, monkeypatch)
    connection, _ = _connection(installer.BUNDLE_SQL_VERSION - 1)
    with pytest.raises(installer.ProcedureInstallError, match="backend debe actualizarse"):
        installer.validate_migrations(
            connect=MagicMock(return_value=connection), connection_string="fixture", timeout=5,
            target_version=installer.BUNDLE_SQL_VERSION + 1,
        )
    connection.rollback.assert_called_once()
