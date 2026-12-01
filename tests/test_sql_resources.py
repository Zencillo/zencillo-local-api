from unittest.mock import MagicMock
from pathlib import Path

import pytest

from app.config import Settings
from app.core.database import SqlDatabase
from app.modules.article.repository import ArticleQuery, load_query
from app.modules.article.schemas import VehicleType
from tools.run_phase6_demo import REFERENCES


def test_embedded_catalog_queries_are_exec_procedures():
    expected = {
        ArticleQuery.VEHICLE_TYPES: "SP_TipoVehiculo",
        ArticleQuery.EXPENSE_TYPES: "SP_GastoTipo",
        ArticleQuery.ROUNDING_CONFIG: "SP_ConfiguracionRedondeo",
        ArticleQuery.FUELS: "SP_Combustible",
    }
    assert set(expected) <= set(ArticleQuery)
    for query, procedure in expected.items():
        sql = load_query(query).upper()
        assert sql.lstrip().startswith("EXEC ")
        assert procedure.upper() in sql
    # REFERENCES en phase6 sigue siendo el SELECT legado para comparar filas ODBC vs HTTP.
    assert "SELECT" in REFERENCES["ListarTiposVehiculo"][0].upper()


@pytest.mark.parametrize("value", ["vehicle_types.sql", "../../.env", "SELECT 1"])
def test_loader_refuses_raw_names_paths_and_sql(value):
    with pytest.raises(TypeError):
        load_query(value)


def test_database_binds_parameters_separately():
    settings = MagicMock(spec=Settings)
    settings.connection_string = "test-only"
    settings.sql_timeout = 5
    connect = MagicMock()
    cursor = connect.return_value.cursor.return_value
    cursor.description = [("idtipovehiculo",), ("tipovehiculo",)]
    cursor.fetchall.return_value = []
    statement = "SELECT idtipovehiculo, tipovehiculo FROM tipo_vehiculo WHERE tipovehiculo = ?"
    parameter = "O'Reilly; --"
    assert SqlDatabase(settings, connect).read(
        statement, VehicleType, parameters=(parameter,),
    ) == []
    cursor.execute.assert_called_once_with(statement, parameter)


def test_generated_procedures_do_not_add_station_authorization_guards():
    root = Path(__file__).parents[1]
    procedure_text = "\n".join(
        path.read_text(encoding="utf8")
        for path in (root / "sql" / "procedures").rglob("*.sql")
    )
    forbidden = (
        "Estación SQL no autorizada",
        "Turno no autorizado",
        "Cara no autorizada para la estación",
    )
    assert all(value not in procedure_text for value in forbidden)

    for module in ("invoice", "dispatch", "price", "shift"):
        operations = (root / "app" / "modules" / module / "operations.py").read_text(
            encoding="utf8"
        )
        assert "station.split(" not in operations
        assert "station.rsplit(" not in operations
