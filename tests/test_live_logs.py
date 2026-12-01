import json
from datetime import datetime

from app.core.live_logs import LiveLogs


def test_history_txt_is_sanitized_and_uses_three_hour_bucket(tmp_path, monkeypatch):
    class FixedDateTime:
        @classmethod
        def now(cls):
            return datetime.fromisoformat("2026-12-01T14:15:00-05:00")

    monkeypatch.setattr("app.core.live_logs.datetime", FixedDateTime)
    logs = LiveLogs(history_dir=tmp_path)
    logs.add(
        "OperacionDemo", 200, 25,
        request={"id": 7, "password": "hidden", "identificacion": "secret"},
        response={"success": True, "data": {"items": [{"Valor": 1}]}},
        error={
            "procedure": "SP_Demo", "sqlstate": "42000",
            "detail": "Error de sintaxis",
        },
    )

    target = tmp_path / "local_api_2026-12-01_1200.txt"
    row = json.loads(target.read_text(encoding="utf-8"))
    assert row["operation"] == "OperacionDemo"
    assert row["request"] == {"id": 7, "password": "***", "identificacion": "***"}
    assert row["response"]["data"]["items"] == [{"Valor": 1}]
    assert row["error"] == {
        "procedure": "SP_Demo", "sqlstate": "42000",
        "detail": "Error de sintaxis",
    }
    assert "hidden" not in target.read_text(encoding="utf-8")
