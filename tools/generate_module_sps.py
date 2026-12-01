"""Genera SP_ desde queries .sql (license/shift/invoice) y reemplaza por EXEC parametrizado.

Tipado: este generador aplica heurísticas locales del texto SQL (DECLARE, CONVERT(XML),
TOP, ? IS NOT NULL → int, alias.col). Las longitudes/precisiones exactas de columna
requieren `tools/regenerate_typed_sps.py` contra DEMO (INFORMATION_SCHEMA + de329bd).
No usar nvarchar(max)/nvarchar(4000) como tipo genérico por defecto.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "app" / "modules"
PROCS = ROOT / "sql" / "procedures"

# Archivos que solo delegan a SP legado existente (sin lógica local) se dejan.
PURE_EXEC_OK = re.compile(
    r"(?is)^\s*EXEC\s+dbo\.(spCashBack|spEvaluateDiscount|sp_InsertarActaEntrega|"
    r"InvoiceFast|InvoiceFastConversion|FacturacionRDComplete|ActualizarDatosFacturaYCliente|"
    r"spUpsertResolucion|sp_InsertarActualizarConfigCapturador_LlaveValorXML)\b"
)

# Mutaciones sensibles a rowcount: no SET NOCOUNT ON
WRITE_STEMS = {
    # license
    "delete_certifier_setting", "insert_capturer_setting", "insert_certifier_setting",
    "insert_loyalty_type", "update_capturer_setting", "update_initial_environment",
    "update_initial_settings", "upsert_capturer_setting", "refresh_payment",
    "upsert_ecuador_setting", "upsert_zeta_config", "refresh_initial", "refresh_capturer",
    # shift
    "close_shift", "close_zeta", "delete_all_presets", "delete_presets", "final_nozzle",
    "initial_nozzle", "insert_shift_expense", "mark_invoicing", "open_shift", "open_zeta",
    "station_scope",
    # invoice
    "apply_raffle", "authorization_pending_update", "credit_sale_insert", "credit_sale_xml",
    "external_authorization_insert", "external_authorization_update", "insert_credit_note",
    "insert_preset", "reset_pending_sales", "sale_check_insert", "sale_xml",
    "update_conversion_cufe", "update_credit_sale", "update_credit_sale_delivery",
    "update_cufe", "update_inventory", "update_loyalty", "update_loyalty_state",
    "update_printer_width", "update_sale_check", "void_invoice", "voided_payment_insert",
    "voided_payment_update", "cashback_insert", "complete_invoice", "cashback_rows",
    "exchange_value", "invoice_number", "sale_sequence", "upsert_resolution",
    "delivery_insert", "evaluate_discount", "invoice_conversion", "invoice_fast_insert",
    "invoice_rd", "update_invoice_customer",
}


def pascal(stem: str) -> str:
    return "".join(part.capitalize() for part in stem.replace("-", "_").split("_"))


def proc_name(module: str, stem: str) -> str:
    # Prefijo por módulo para evitar colisiones entre shift/license open_shift, etc.
    prefix = {
        "license": "SP_Lic",
        "shift": "SP_Shift",
        "invoice": "SP_Inv",
    }[module]
    return f"{prefix}_{pascal(stem)}"


def count_placeholders(sql: str) -> int:
    # No contar '?' dentro de literales string simples de forma perfecta; sufficit para estos archivos.
    # Excluir patrones LIKE '%[^0-9]%' ya convertidos; contar ? sueltos.
    total = 0
    in_str = False
    i = 0
    while i < len(sql):
        ch = sql[i]
        if ch == "'":
            if in_str and i + 1 < len(sql) and sql[i + 1] == "'":
                i += 2
                continue
            in_str = not in_str
            i += 1
            continue
        if not in_str and ch == "?":
            total += 1
        i += 1
    return total


def replace_placeholders(sql: str) -> tuple[str, list[str]]:
    names: list[str] = []
    out: list[str] = []
    in_str = False
    i = 0
    n = 0
    while i < len(sql):
        ch = sql[i]
        if ch == "'":
            if in_str and i + 1 < len(sql) and sql[i + 1] == "'":
                out.append("''")
                i += 2
                continue
            in_str = not in_str
            out.append(ch)
            i += 1
            continue
        if not in_str and ch == "?":
            n += 1
            name = f"@p{n}"
            names.append(name)
            out.append(name)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), names


def is_pure_existing_exec(text: str) -> bool:
    return bool(PURE_EXEC_OK.match(text.strip()))


def infer_param_types_from_sql(sql: str, names: list[str]) -> list[str]:
    """Heurística local sin DEMO. Sin fallback genérico: error si no hay señal."""
    types: list[str] = []
    idx = 0
    for m in re.finditer(r"\?", sql):
        idx += 1
        if idx > len(names):
            break
        left = sql[max(0, m.start() - 200): m.start()]
        right = sql[m.end(): m.end() + 40]
        if re.match(r"\s+IS\s+NOT\s+NULL\b", right, re.I):
            types.append("int")
            continue
        if re.match(r"\s+IS\s+NULL\b", right, re.I):
            if re.search(r"\bcase\s+when\s+$", left, re.I):
                types.append("nvarchar(max)")
            else:
                types.append("int")
            continue
        if re.search(r"convert\s*\(\s*xml\s*,\s*$", left, re.I):
            types.append("nvarchar(max)")
            continue
        if re.search(r"top\s*\(\s*$", left, re.I):
            types.append("int")
            continue
        dm = re.search(r"@\w+\s+([a-zA-Z0-9_]+(?:\([^)]*\))?)\s*=\s*$", left, re.I)
        if dm:
            types.append(" ".join(dm.group(1).split()))
            continue
        conv = re.search(r"convert\s*\(\s*([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)\s*,\s*$", left, re.I)
        if conv:
            types.append(" ".join(conv.group(1).split()))
            continue
        qm = re.search(r"(?:(\w+)\.)?(\w+)\s*=\s*$", left, re.I)
        if qm:
            # Sin DEMO no hay longitudes reales: exigir regenerate_typed_sps.py
            raise RuntimeError(
                f"Tipo de columna '{qm.group(0)}?' requiere DEMO "
                f"(tools/regenerate_typed_sps.py); no se inventa nvarchar(100)."
            )
        raise RuntimeError(
            f"Placeholder #{idx} sin señal de tipo; no hay fallback genérico."
        )
    if len(types) < len(names):
        raise RuntimeError(f"Tipos incompletos: {len(types)}/{len(names)}")
    return types[: len(names)]


def build_procedure(module: str, stem: str, sql: str) -> str:
    body, names = replace_placeholders(sql)
    # open_shifts: CSV + LIKE (compat_level 100 / sin STRING_SPLIT)
    if stem == "open_shifts" and "{{ISLAS}}" in sql:
        body = sql.replace(
            "Isla IN ({{ISLAS}})",
            "(N',' + @IslasCsv + N',') LIKE (N'%,' + CAST(Isla AS nvarchar(20)) + N',%')",
        )
        names = ["@IslasCsv"]
        params = "    @IslasCsv nvarchar(max)"
    else:
        typed = infer_param_types_from_sql(sql, names)
        params = ",\n".join(
            f"    {name} {typ} = NULL" for name, typ in zip(names, typed, strict=True)
        ) if names else ""

    # Casts for TOP/XML que ODBC enviaba tipados.
    for idx, _ in enumerate(names, start=1):
        body = re.sub(
            rf"\bTOP\s*\(\s*@p{idx}\s*\)",
            rf"TOP (CAST(@p{idx} AS int))",
            body,
            flags=re.IGNORECASE,
        )
        body = re.sub(
            rf"CONVERT\s*\(\s*XML\s*,\s*@p{idx}\s*\)",
            rf"CONVERT(XML, CONVERT(nvarchar(max), @p{idx}))",
            body,
            flags=re.IGNORECASE,
        )

    nocount = stem not in WRITE_STEMS
    name = proc_name(module, stem)
    header = f"CREATE OR ALTER PROCEDURE dbo.{name}"
    if params:
        header += "\n" + params
    lines = [
        f"-- Generado desde app/modules/{module}/queries/{stem}.sql",
        header,
        "WITH ENCRYPTION",
        "AS",
        "BEGIN",
    ]
    if nocount:
        lines.append("    SET NOCOUNT ON;")
    indented = "\n".join(("    " + line if line.strip() else line) for line in body.strip().splitlines())
    lines.append(indented)
    if not indented.rstrip().endswith(";"):
        lines[-1] = lines[-1] + ";"
    lines.append("END;")
    lines.append("")
    return "\n".join(lines), name, names


def build_exec_call(name: str, param_names: list[str], special_open_shifts: bool = False) -> str:
    if special_open_shifts:
        # Python still builds CSV into one bind
        return f"EXEC dbo.{name} @IslasCsv = ?;\n"
    if not param_names:
        return f"EXEC dbo.{name};\n"
    assigns = ",\n    ".join(f"{pname} = ?" for pname in param_names)
    return f"EXEC dbo.{name}\n    {assigns};\n"


def process_module(module: str) -> list[tuple[str, str]]:
    query_dir = MODULES / module / "queries"
    out_dir = PROCS / module
    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[tuple[str, str]] = []
    for path in sorted(query_dir.glob("*.sql")):
        stem = path.stem
        text = path.read_text(encoding="utf-8")
        if is_pure_existing_exec(text):
            print(f"SKIP pure EXEC {module}/{path.name}")
            continue
        # Already converted to our SP_?
        if re.match(r"(?is)^\s*EXEC\s+dbo\.SP_", text.strip()):
            print(f"SKIP already SP_ {module}/{path.name}")
            continue
        special = stem == "open_shifts"
        if special:
            # CSV + LIKE (compat 100). Tipado fino vía regenerate_typed_sps.py.
            sql = text
            name = proc_name(module, stem)
            body = sql.replace(
                "Isla IN ({{ISLAS}})",
                "(N',' + @IslasCsv + N',') LIKE (N'%,' + CAST(Isla AS nvarchar(20)) + N',%')",
            )
            proc_sql = (
                f"-- Generado desde app/modules/{module}/queries/{stem}.sql\n"
                f"-- DEMO compat_level 100: filtro CSV con LIKE (sin STRING_SPLIT).\n"
                f"CREATE OR ALTER PROCEDURE dbo.{name}\n"
                f"    @IslasCsv nvarchar(max)\n"
                f"WITH ENCRYPTION\n"
                f"AS\nBEGIN\n    SET NOCOUNT ON;\n"
                + "\n".join("    " + ln if ln.strip() else ln for ln in body.strip().splitlines())
                + "\nEND;\n"
            )
            names = ["@IslasCsv"]
        else:
            proc_sql, name, names = build_procedure(module, stem, text)
        (out_dir / f"{name}.sql").write_text(proc_sql, encoding="utf-8", newline="\n")
        path.write_text(build_exec_call(name, names, special_open_shifts=special), encoding="utf-8", newline="\n")
        created.append((module, name))
        print(f"OK {module}/{path.name} -> {name} params={len(names)}")
    return created


def main():
    all_created: list[tuple[str, str]] = []
    for module in ("license", "shift", "invoice"):
        all_created.extend(process_module(module))
    print(f"TOTAL created/updated: {len(all_created)}")


if __name__ == "__main__":
    main()
