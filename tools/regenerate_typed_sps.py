"""Regenera SP_Lic_/SP_Shift_/SP_Inv_ desde de329bd con tipos reales + WITH ENCRYPTION."""
from __future__ import annotations

import argparse
import re
import subprocess
from contextlib import closing
from pathlib import Path

from tools.compare_sql_clients import odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require
from tools.generate_module_sps import (
    WRITE_STEMS,
    is_pure_existing_exec,
    pascal,
    proc_name,
    replace_placeholders,
)

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "app" / "modules"
PROCS = ROOT / "sql" / "procedures"
BASE = "de329bd"

# Stems whose DEMO body must keep post-migration schema fixes (not raw de329bd).
KEEP_CURRENT_BODY = {
    "invoice": {
        "external_authorization_insert",  # ConfiguracionInicial guard
        "preset_history_station",  # Isla + ConfiguracionInicial
        "voided_payment_update",  # Isla + ConfiguracionInicial
    },
    "shift": {
        "open_shifts",  # CSV LIKE for compat 100
        "close_shift",  # DEMO: HoraCierre/FechaCierre int (no datetime)
    },
}


def git_show(path: str) -> str | None:
    try:
        return subprocess.check_output(
            ["git", "show", f"{BASE}:{path}"], cwd=ROOT, stderr=subprocess.DEVNULL,
        ).decode("utf-8", errors="replace")
    except subprocess.CalledProcessError:
        return None


def load_columns(cursor) -> dict[tuple[str, str], str]:
    cursor.execute(
        """
        SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE,
               CHARACTER_MAXIMUM_LENGTH, NUMERIC_PRECISION, NUMERIC_SCALE
        FROM INFORMATION_SCHEMA.COLUMNS
        """
    )
    out = {}
    for table, col, dtype, charlen, prec, scale in cursor.fetchall():
        d = dtype.lower()
        if d in {"varchar", "nvarchar", "char", "nchar", "varbinary"}:
            typ = f"{d}(max)" if charlen is None or int(charlen) < 0 else f"{d}({int(charlen)})"
        elif d in {"decimal", "numeric"}:
            typ = f"{d}({int(prec)},{int(scale)})"
        else:
            typ = d
        out[(table.lower(), col.lower())] = typ
    return out


def load_proc_param_types(cursor, name: str) -> list[str]:
    cursor.execute(
        """
        SELECT TYPE_NAME(user_type_id), max_length, precision, scale
        FROM sys.parameters WHERE object_id = OBJECT_ID(?)
        ORDER BY parameter_id
        """,
        f"dbo.{name}",
    )
    types = []
    for typ, max_len, prec, scale in cursor.fetchall():
        t = (typ or "nvarchar").lower()
        if t in {"varchar", "nvarchar", "varbinary", "char", "nchar"}:
            if max_len == -1:
                types.append(f"{t}(max)")
            else:
                n = max(1, int(max_len) // (2 if t.startswith("n") else 1))
                types.append(f"{t}({n})")
        elif t in {"decimal", "numeric"}:
            types.append(f"{t}({int(prec)},{int(scale)})")
        else:
            types.append(t)
    return types


def map_insert_types(sql: str, columns: dict[tuple[str, str], str]) -> dict[int, str]:
    mapping: dict[int, str] = {}
    for im in re.finditer(
        r"insert\s+into\s+(?:dbo\.)?(\w+)\s*\(([^)]+)\)\s*values\s*\(([^)]+)\)",
        sql, re.I | re.S,
    ):
        table = im.group(1).lower()
        cols = [c.strip().strip("[]").lower() for c in im.group(2).split(",")]
        values_start = im.start(3)
        slot = 0
        for vm in re.finditer(r"\?", im.group(3)):
            global_idx = sql[: values_start + vm.start() + 1].count("?")
            if slot < len(cols):
                typ = columns.get((table, cols[slot]))
                if typ:
                    mapping[global_idx] = typ
            slot += 1
    return mapping


def table_aliases(sql: str) -> dict[str, str]:
    """Map alias/table-name → table-name from FROM/JOIN/UPDATE/INTO."""
    aliases: dict[str, str] = {}
    for m in re.finditer(
        r"(?:from|join|update|into)\s+(?:dbo\.)?(\w+)(?:\s+(?:AS\s+)?(\w+))?",
        sql, re.I,
    ):
        table = m.group(1).lower()
        alias = (m.group(2) or table).lower()
        if alias in {"set", "where", "with", "on", "and", "or", "inner", "left", "right", "outer", "join"}:
            aliases[table] = table
            continue
        aliases[alias] = table
        aliases[table] = table
    return aliases


def resolve_column(
    columns: dict[tuple[str, str], str],
    aliases: dict[str, str],
    qualifier: str | None,
    col: str,
) -> str | None:
    col = col.lower()
    if qualifier:
        table = aliases.get(qualifier.lower())
        if table and (table, col) in columns:
            return columns[(table, col)]
    matches = [typ for (t, c), typ in columns.items() if c == col]
    if len(matches) == 1:
        return matches[0]
    # Prefer TurnoEmpleado / common station tables when ambiguous
    for preferred in ("turnoempleado", "configuracioninicial", "venta", "facturacliente"):
        if (preferred, col) in columns:
            return columns[(preferred, col)]
    return None


def map_update_where_types(sql: str, columns: dict[tuple[str, str], str]) -> dict[int, str]:
    mapping: dict[int, str] = {}
    aliases = table_aliases(sql)
    q = 0
    for m in re.finditer(r"\?", sql):
        q += 1
        left = sql[max(0, m.start() - 200): m.start()]
        right = sql[m.end(): m.end() + 40]
        # Station sentinels: "? IS NOT NULL" → int.
        if re.match(r"\s+IS\s+NOT\s+NULL\b", right, re.I):
            mapping[q] = "int"
            continue
        # "? IS NULL": IF-guard station ints vs CASE WHEN XML null-check.
        if re.match(r"\s+IS\s+NULL\b", right, re.I):
            if re.search(r"\bcase\s+when\s+$", left, re.I):
                mapping[q] = "nvarchar(max)"
            else:
                mapping[q] = "int"
            continue
        if re.search(r"convert\s*\(\s*xml\s*,\s*$", left, re.I):
            mapping[q] = "nvarchar(max)"
            continue
        if re.search(r"top\s*\(\s*$", left, re.I):
            mapping[q] = "int"
            continue
        # CAST(? AS type) / CONVERT(type, ?)
        cast_m = re.search(r"cast\s*\(\s*$", left, re.I)
        if cast_m:
            cm = re.match(r"\s+AS\s+([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)", right, re.I)
            if cm:
                mapping[q] = " ".join(cm.group(1).split())
                continue
        conv = re.search(r"convert\s*\(\s*([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)\s*,\s*$", left, re.I)
        if conv:
            mapping[q] = " ".join(conv.group(1).split())
            continue
        # DECLARE @x type = ?
        dm = re.search(r"@\w+\s+([a-zA-Z0-9_]+(?:\([^)]*\))?)\s*=\s*$", left, re.I)
        if dm:
            mapping[q] = " ".join(dm.group(1).split())
            continue
        # alias.col = ?  or  col = ?
        qm = re.search(r"(?:(\w+)\.)?(\w+)\s*=\s*$", left, re.I)
        if qm:
            typ = resolve_column(columns, aliases, qm.group(1), qm.group(2))
            if typ:
                mapping[q] = typ
                continue
        # col IN (?) / LIKE ?
        lm = re.search(r"(?:(\w+)\.)?(\w+)\s+(?:in|like)\s*\(?\s*$", left, re.I)
        if lm:
            typ = resolve_column(columns, aliases, lm.group(1), lm.group(2))
            if typ:
                mapping[q] = typ
    return mapping


def infer_types(original: str, columns: dict, cursor, body_after: str) -> list[str | None]:
    """Infer types; None = undetermined. No fallback genérico."""
    n = original.count("?")
    types: list[str | None] = [None] * n
    for idx, typ in {**map_update_where_types(original, columns), **map_insert_types(original, columns)}.items():
        if 1 <= idx <= n:
            types[idx - 1] = typ

    # CompleteInvoice / wrappers: EXEC legacy with station guard prefix
    if re.search(r"SP_GET_FACTURAS_CLIENTE_COMPLETE", body_after, re.I):
        types = ["int", "int", "int"]
        types.extend(load_proc_param_types(cursor, "SP_GET_FACTURAS_CLIENTE_COMPLETE"))
        return types

    # Pure EXEC legacy inside generated body
    em = re.search(r"EXEC\s+dbo\.(\w+)", body_after, re.I)
    if em and not re.search(r"\b(SELECT|INSERT|UPDATE|DELETE)\b", body_after, re.I):
        return load_proc_param_types(cursor, em.group(1))

    # Guard IF ... ELSE EXEC legacy: tipar args del EXEC con sys.parameters
    em2 = re.search(r"EXEC\s+dbo\.(\w+)\s+(.*?)(?:;|\Z)", body_after, re.I | re.S)
    if em2:
        legacy = load_proc_param_types(cursor, em2.group(1))
        exec_params = re.findall(r"@p(\d+)", em2.group(2))
        for i, pnum in enumerate(exec_params):
            idx = int(pnum)
            if 1 <= idx <= n and i < len(legacy):
                types[idx - 1] = legacy[i]

    return types


def build_proc(module: str, stem: str, original: str, param_types: list[str]) -> tuple[str, str, list[str]]:
    if stem == "open_shifts":
        # Keep current DEMO-compatible body
        current = (PROCS / module / f"{proc_name(module, stem)}.sql").read_text(encoding="utf-8")
        return current, proc_name(module, stem), ["@IslasCsv"]

    if stem in KEEP_CURRENT_BODY.get(module, ()):
        path = PROCS / module / f"{proc_name(module, stem)}.sql"
        text = path.read_text(encoding="utf-8")
        # Retype header only if @pN present
        return text, proc_name(module, stem), re.findall(r"(@p\d+|@IslasCsv)", text)

    body, names = replace_placeholders(original)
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

    if len(param_types) < len(names):
        missing = names[len(param_types) :]
        raise RuntimeError(f"Tipos incompletos para {stem}: faltan {missing}")
    param_types = param_types[: len(names)]
    undetermined = [n for n, t in zip(names, param_types, strict=True) if not t]
    if undetermined:
        raise RuntimeError(
            f"Tipo indeterminado (sin fallback) en {stem}: {undetermined}. "
            "Aporte INFORMATION_SCHEMA / DECLARE / sys.parameters."
        )

    params = ",\n".join(
        f"    {name} {typ} = NULL" for name, typ in zip(names, param_types, strict=True)
    ) if names else ""

    nocount = stem not in WRITE_STEMS
    name = proc_name(module, stem)
    header = f"CREATE OR ALTER PROCEDURE dbo.{name}"
    if params:
        header += "\n" + params
    lines = [
        f"-- Regenerado tipado desde {BASE}:app/modules/{module}/queries/{stem}.sql",
        header,
        "WITH ENCRYPTION",
        "AS",
        "BEGIN",
    ]
    if nocount:
        lines.append("    SET NOCOUNT ON;")
    indented = "\n".join(("    " + ln if ln.strip() else ln) for ln in body.strip().splitlines())
    lines.append(indented)
    if not indented.rstrip().endswith(";"):
        lines[-1] += ";"
    lines.append("END;")
    lines.append("")
    return "\n".join(lines), name, names


def build_exec(name: str, names: list[str], open_shifts: bool = False) -> str:
    if open_shifts:
        return f"EXEC dbo.{name} @IslasCsv = ?;\n"
    if not names:
        return f"EXEC dbo.{name};\n"
    assigns = ",\n    ".join(f"{n} = ?" for n in names)
    return f"EXEC dbo.{name}\n    {assigns};\n"


def retype_keep_body(path: Path, columns: dict, cursor) -> None:
    """Only fix parameter types on KEEP_CURRENT_BODY procedures."""
    text = path.read_text(encoding="utf-8")
    m = re.search(
        r"(CREATE\s+OR\s+ALTER\s+PROCEDURE\s+dbo\.\w+\s*)(.*?)(\nWITH\s+ENCRYPTION\s*\nAS\b)",
        text, re.I | re.S,
    )
    if not m or "@p" not in m.group(2):
        return
    module = path.parent.name
    stem = stem_from_sp(path.stem, module)
    # DEMO CloseShift: HoraCierre/FechaCierre int; XML sentinel + payload nvarchar(max)
    if stem == "close_shift":
        types = ["int", "nvarchar(max)", "nvarchar(max)", "int", "int", "int"]
    else:
        original = git_show(f"app/modules/{module}/queries/{stem}.sql") if stem else None
        if not original:
            return
        types = infer_types(original, columns, cursor, m.group(0) + text[m.end():])
    params = m.group(2)
    idx = 0

    def repl(pm: re.Match) -> str:
        nonlocal idx
        idx += 1
        if idx > len(types) or not types[idx - 1]:
            raise RuntimeError(f"Tipo indeterminado en {path.name} param #{idx}")
        typ = types[idx - 1]
        null = " = NULL" if re.search(r"=\s*NULL", pm.group(0), re.I) else ""
        return f"{pm.group(1)} {typ}{null}"

    new_params = re.sub(
        r"(@p\d+)\s+[a-zA-Z0-9_]+(?:\s*\([^)]*\))?(?:\s*=\s*NULL)?(?=,|\n|$)",
        repl, params, flags=re.I,
    )
    path.write_text(text[: m.start()] + m.group(1) + new_params + m.group(3) + text[m.end():],
                    encoding="utf-8", newline="\n")


def stem_from_sp(name: str, module: str) -> str | None:
    prefixes = {"license": "SP_Lic_", "shift": "SP_Shift_", "invoice": "SP_Inv_"}
    pref = prefixes[module]
    if not name.startswith(pref):
        return None
    pascal_name = name[len(pref):]
    parts = re.findall(r"[A-Z]+(?=[A-Z][a-z]|[0-9]|$)|[A-Z]?[a-z]+|[0-9]+", pascal_name)
    return "_".join(p.lower() for p in parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_tls_options(parser)
    args = parser.parse_args()
    user, password = require()
    verify = not accept_exception(args)

    report = []
    with closing(odbc_connect(18, user, password, None, verify=verify)) as conn:
        conn.timeout = 60
        with closing(conn.cursor()) as cursor:
            columns = load_columns(cursor)
            for module in ("license", "shift", "invoice"):
                qdir = MODULES / module / "queries"
                out_dir = PROCS / module
                out_dir.mkdir(parents=True, exist_ok=True)
                for qpath in sorted(qdir.glob("*.sql")):
                    stem = qpath.stem
                    current_query = qpath.read_text(encoding="utf-8")
                    if is_pure_existing_exec(current_query) or (
                        re.match(r"(?is)^\s*EXEC\s+dbo\.(spCashBack|spEvaluateDiscount|sp_InsertarActaEntrega|"
                                 r"InvoiceFast|InvoiceFastConversion|FacturacionRDComplete|"
                                 r"ActualizarDatosFacturaYCliente|spUpsertResolucion)\b", current_query.strip())
                    ):
                        print("SKIP legacy EXEC", module, stem)
                        continue
                    # Prefer original from de329bd; if missing use current only for keep list
                    original = git_show(f"app/modules/{module}/queries/{stem}.sql")
                    if original is None:
                        print("SKIP missing original", module, stem)
                        continue
                    if is_pure_existing_exec(original):
                        print("SKIP pure original EXEC", module, stem)
                        continue

                    # For keep-body stems, only retype existing file
                    if stem in KEEP_CURRENT_BODY.get(module, ()):
                        sp_path = out_dir / f"{proc_name(module, stem)}.sql"
                        if sp_path.exists():
                            retype_keep_body(sp_path, columns, cursor)
                            # ensure query stays EXEC
                            names = re.findall(r"(@p\d+|@IslasCsv)", sp_path.read_text(encoding="utf-8"))
                            # unique preserve order for header params only
                            header_names = []
                            for n in names:
                                if n not in header_names and (n.startswith("@p") or n == "@IslasCsv"):
                                    header_names.append(n)
                            qpath.write_text(
                                build_exec(proc_name(module, stem), header_names, open_shifts=(stem == "open_shifts")),
                                encoding="utf-8", newline="\n",
                            )
                            print("KEEP+retype", module, stem)
                        continue

                    body_probe = replace_placeholders(original)[0]
                    param_types = infer_types(original, columns, cursor, body_probe)
                    proc_sql, name, names = build_proc(module, stem, original, param_types)
                    # Re-infer using final body for legacy EXEC detection inside build
                    param_types = infer_types(original, columns, cursor, proc_sql)
                    proc_sql, name, names = build_proc(module, stem, original, param_types)
                    (out_dir / f"{name}.sql").write_text(proc_sql, encoding="utf-8", newline="\n")
                    qpath.write_text(build_exec(name, names), encoding="utf-8", newline="\n")
                    report.append((name, list(zip(names, param_types[: len(names)], strict=False))))
                    print("OK", module, stem, "->", name, "params", len(names))

    # Bridge: tipar parámetros nombrados solo si la tabla existe en DEMO.
    # No aplicar fallback genérico (rompe tipos manuales / tablas ausentes).
    bridge_dir = PROCS / "bridge"
    if bridge_dir.is_dir():
        for path in sorted(bridge_dir.glob("SP_Bridge_*.sql")):
            text = path.read_text(encoding="utf-8")
            m = re.search(
                r"(CREATE\s+OR\s+ALTER\s+PROCEDURE\s+dbo\.\w+\s*)(.*?)(\nWITH\s+ENCRYPTION\s*\nAS\b)",
                text, re.I | re.S,
            )
            if not m or "@" not in m.group(2):
                continue
            im = re.search(
                r"insert\s+into\s+(?:dbo\.)?(\w+)\s*\(([^)]+)\)\s*values\s*\(([^)]+)\)",
                text, re.I | re.S,
            )
            um = re.search(
                r"update\s+(?:dbo\.)?(\w+)\s+set\s+",
                text, re.I | re.S,
            )
            param_types: dict[str, str] = {}
            table = None
            if im:
                table = im.group(1).lower()
                cols = [c.strip().strip("[]").lower() for c in im.group(2).split(",")]
                vals = [v.strip() for v in im.group(3).split(",")]
                for col, val in zip(cols, vals, strict=False):
                    if val.startswith("@") and (table, col) in columns:
                        param_types[val] = columns[(table, col)]
            elif um:
                table = um.group(1).lower()
            if table is None or not any(t == table for t, _ in columns):
                print("BRIDGE skip (no DEMO table)", path.name)
                continue
            if not param_types and im is None:
                print("BRIDGE skip (no mapped params)", path.name)
                continue

            def repl_named(pm: re.Match) -> str:
                name = pm.group(1)
                if name not in param_types:
                    return pm.group(0)
                null = " = NULL" if re.search(r"=\s*NULL", pm.group(0), re.I) else ""
                return f"{name} {param_types[name]}{null}"

            new_params = re.sub(
                r"(@\w+)\s+[a-zA-Z0-9_]+(?:\s*\([^)]*\))?(?:\s*=\s*NULL)?(?=,|\n|$)",
                repl_named, m.group(2), flags=re.I,
            )
            if new_params != m.group(2):
                path.write_text(
                    text[: m.start()] + m.group(1) + new_params + m.group(3) + text[m.end():],
                    encoding="utf-8", newline="\n",
                )
                print("BRIDGE retype", path.name)
            else:
                print("BRIDGE unchanged", path.name)

    n4000 = nmax = 0
    for p in PROCS.rglob("SP_*.sql"):
        body = p.read_text(encoding="utf-8")
        n4000 += len(re.findall(r"nvarchar\(4000\)", body, re.I))
        nmax += len(re.findall(r"nvarchar\(max\)", body, re.I))
    print("remaining nvarchar(4000)", n4000)
    print("remaining nvarchar(max)", nmax)
    print("regenerated", len(report))


if __name__ == "__main__":
    main()
