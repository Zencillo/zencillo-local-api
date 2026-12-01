"""Valida firmas SP contra contratos independientes (no contra sí mismos)."""
from __future__ import annotations

import re
from pathlib import Path

from tools.independent_sp_param_contracts import (
    INDEPENDENT_SIGNATURES,
    JUSTIFIED_NVARCHAR100,
    JUSTIFIED_NVARCHAR_MAX,
    expected_types_flat,
)

ROOT = Path(__file__).resolve().parents[1]
PROCS = ROOT / "sql" / "procedures"
HEADER_RE = re.compile(
    r"CREATE\s+OR\s+ALTER\s+PROCEDURE\s+dbo\.(\w+)\s*(.*?)\nWITH\s+ENCRYPTION\s*\nAS\b",
    re.I | re.S,
)
PARAM_RE = re.compile(
    r"(@\w+)\s+([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)",
    re.I,
)


def _headers() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for path in sorted(PROCS.rglob("SP_*.sql")):
        text = path.read_text(encoding="utf-8")
        m = HEADER_RE.search(text)
        if not m:
            continue
        params = {
            pm.group(1): re.sub(r"\s+", "", pm.group(2).lower())
            for pm in PARAM_RE.finditer(m.group(2))
        }
        out[m.group(1)] = params
    return out


def test_independent_contracts_are_not_loaded_from_procedures():
    # El módulo de contratos no debe abrir archivos de procedimientos.
    src = (ROOT / "tools" / "independent_sp_param_contracts.py").read_text(encoding="utf-8")
    assert "Path(" not in src
    assert "open(" not in src
    assert "read_text" not in src
    assert "glob(" not in src
    assert INDEPENDENT_SIGNATURES
    assert len(JUSTIFIED_NVARCHAR_MAX) == 9


def test_no_unjustified_nvarchar100_fallback():
    headers = _headers()
    bad = [
        f"{sp}.{pname}"
        for sp, params in headers.items()
        for pname, typ in params.items()
        if typ == "nvarchar(100)" and f"{sp}.{pname}" not in JUSTIFIED_NVARCHAR100
    ]
    assert not bad, f"nvarchar(100) sin justificación: {bad}"


def test_expected_signatures_match_independent_contracts():
    """Compara procedimientos instalados/en disco vs contratos independientes."""
    headers = _headers()
    expected = expected_types_flat()
    mismatches = []
    for sp, want in expected.items():
        got = headers.get(sp)
        assert got is not None, f"Falta procedimiento {sp}"
        for pname, typ in want.items():
            actual = got.get(pname)
            if actual != typ.lower().replace(" ", ""):
                mismatches.append(f"{sp}.{pname}: want={typ} got={actual}")
    assert not mismatches, "Firmas divergentes vs contratos independientes:\n" + "\n".join(
        mismatches
    )


def test_justified_nvarchar_max_present():
    headers = _headers()
    missing = []
    for key, _src in JUSTIFIED_NVARCHAR_MAX.items():
        sp, pname = key.split(".", 1)
        typ = headers.get(sp, {}).get(pname)
        if typ != "nvarchar(max)":
            missing.append(f"{key} got={typ}")
    assert not missing, missing


def test_regenerate_and_retype_have_no_generic_fallback():
    regen = (ROOT / "tools" / "regenerate_typed_sps.py").read_text(encoding="utf-8")
    retype = (ROOT / "tools" / "retype_generated_sps.py").read_text(encoding="utf-8")
    assert '["nvarchar(100)"]' not in regen
    assert "fallback estrecho" not in regen
    assert 'new_type = "nvarchar(4000)"' not in retype
    assert "nvarchar(4000)" not in retype or "No hay fallback nvarchar(4000)" in retype
