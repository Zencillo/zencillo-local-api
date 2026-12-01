"""Retipa @pN en SP_Lic_/SP_Shift_/SP_Inv_ con DECLARE original, columnas tipadas y contexto SQL."""
from __future__ import annotations

import argparse
import re
import subprocess
from contextlib import closing
from pathlib import Path

from tools.compare_sql_clients import odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require

ROOT = Path(__file__).resolve().parents[1]
PROCS = ROOT / "sql" / "procedures"
BASE_COMMIT = "de329bd"  # queries pre-migración (4228658 solo README)

PARAM_HEADER_RE = re.compile(
    r"(CREATE\s+OR\s+ALTER\s+PROCEDURE\s+dbo\.(\w+)\s*)(.*?)(\nWITH\s+ENCRYPTION\s*\nAS\b)",
    re.IGNORECASE | re.DOTALL,
)
P_PARAM_RE = re.compile(
    r"(@p\d+)\s+([\w\(\),\s]+?)(\s*=\s*NULL)?(?=,|\n|$)",
    re.IGNORECASE,
)


def git_show(path: str) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "show", f"{BASE_COMMIT}:{path}"],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return None
    return out.decode("utf-8", errors="replace")


def stem_from_sp(name: str, module: str) -> str | None:
    prefixes = {"license": "SP_Lic_", "shift": "SP_Shift_", "invoice": "SP_Inv_"}
    pref = prefixes[module]
    if not name.startswith(pref):
        return None
    pascal = name[len(pref):]
    parts = re.findall(r"[A-Z]+(?=[A-Z][a-z]|[0-9]|$)|[A-Z]?[a-z]+|[0-9]+", pascal)
    return "_".join(p.lower() for p in parts)


def sql_type(dtype: str, charlen, prec, scale) -> str:
    d = dtype.lower()
    if d in {"varchar", "nvarchar", "char", "nchar", "varbinary"}:
        if charlen is None or int(charlen) < 0:
            return f"{d}(max)"
        return f"{d}({int(charlen)})"
    if d in {"decimal", "numeric"}:
        return f"{d}({int(prec)},{int(scale)})"
    return d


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
        out[(table.lower(), col.lower())] = sql_type(dtype, charlen, prec, scale)
    return out


def load_legacy_params(cursor, proc_name: str) -> list[str]:
    cursor.execute(
        """
        SELECT TYPE_NAME(p.user_type_id), p.max_length, p.precision, p.scale
        FROM sys.parameters p
        WHERE p.object_id = OBJECT_ID(?)
        ORDER BY p.parameter_id
        """,
        f"dbo.{proc_name}",
    )
    types = []
    for typ, max_len, prec, scale in cursor.fetchall():
        t = (typ or "nvarchar").lower()
        if t in {"varchar", "nvarchar", "varbinary", "char", "nchar"}:
            if max_len == -1:
                types.append(f"{t}(max)")
            else:
                n = int(max_len) // (2 if t.startswith("n") else 1)
                types.append(f"{t}({max(1, n)})")
        elif t in {"decimal", "numeric"}:
            types.append(f"{t}({int(prec)},{int(scale)})")
        else:
            types.append(t)
    return types


def parse_original_declares(original: str) -> dict[int, str]:
    """Map sequential ? placeholders that appear in DECLARE @x type = ?."""
    types: dict[int, str] = {}
    # Walk original left-to-right for ? ; if inside a DECLARE assignment, capture type
    declare_spans = [
        (m.start(), m.end())
        for m in re.finditer(r"\bDECLARE\b.*?(?=;|$)", original, re.I | re.S)
    ]
    q = 0
    for m in re.finditer(r"\?", original):
        q += 1
        pos = m.start()
        for start, end in declare_spans:
            if start <= pos <= end:
                chunk = original[start:pos]
                dm = re.search(
                    r"@\w+\s+([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)\s*=\s*$",
                    chunk,
                    re.I,
                )
                if dm:
                    types[q] = " ".join(dm.group(1).split())
                break
    return types


def placeholder_contexts(original: str) -> dict[int, str]:
    """Return ~80 chars of context around each ? in the original query."""
    out = {}
    for i, m in enumerate(re.finditer(r"\?", original), start=1):
        a = max(0, m.start() - 80)
        b = min(len(original), m.end() + 80)
        out[i] = original[a:b]
    return out


def type_from_context(ctx: str, columns: dict[tuple[str, str], str]) -> str | None:
    ctx_l = ctx.lower()

    # INSERT INTO dbo.Table (c1, c2, ...) VALUES (..., ?, ...)
    ins = re.search(
        r"insert\s+into\s+(?:dbo\.)?(\w+)\s*\(([^)]*)\)\s*values\s*\(([^)]*)\)",
        ctx_l,
        re.I | re.S,
    )
    if ins:
        table = ins.group(1)
        cols = [c.strip().strip("[]") for c in ins.group(2).split(",")]
        vals = ins.group(3)
        # find which value slot contains the ? nearest mid-context
        # Approximate: count ? before the matched ? in values list using full ctx
        # Better use relative position of '?' in values string
        # Fall through to simpler UPDATE/SET/WHERE if unsure

    # UPDATE ... SET col = ?
    m = re.search(r"update\s+(?:dbo\.)?(\w+)\s+set\s+(\w+)\s*=\s*\?", ctx_l, re.I)
    if m:
        key = (m.group(1), m.group(2))
        if key in columns:
            return columns[key]

    m = re.search(r"set\s+(\w+)\s*=\s*\?", ctx_l, re.I)
    if m:
        col = m.group(1)
        # prefer ConfiguracionCapturador.valor etc. if table in ctx
        tm = re.search(r"(?:update|into|from|join)\s+(?:dbo\.)?(\w+)", ctx_l, re.I)
        if tm:
            key = (tm.group(1), col)
            if key in columns:
                return columns[key]
        # unique column name
        matches = [t for (t, c), typ in columns.items() if c == col]
        if len(matches) == 1:
            return columns[(matches[0], col)]

    m = re.search(r"where\s+(\w+)\s*=\s*\?", ctx_l, re.I)
    if m:
        col = m.group(1)
        tm = re.search(r"(?:update|from|join|into)\s+(?:dbo\.)?(\w+)", ctx_l, re.I)
        if tm and (tm.group(1), col) in columns:
            return columns[(tm.group(1), col)]
        matches = [t for (t, c) in columns if c == col]
        if len(matches) == 1:
            return columns[(matches[0], col)]

    m = re.search(r"values\s*\([^)]*\?[^)]*\)", ctx_l, re.I)
    if m:
        im = re.search(r"insert\s+into\s+(?:dbo\.)?(\w+)\s*\(([^)]+)\)", ctx_l, re.I)
        if im:
            table = im.group(1)
            cols = [c.strip().strip("[]") for c in im.group(2).split(",")]
            # count which ? index within this values — use number of ? before current in ctx values
            # Find position of ? that is the "focus" (near end of left context / start)
            # Use: how many ? appear before the central ? in the values clause
            vals_match = re.search(r"values\s*\(([^)]*)\)", ctx_l, re.I)
            if vals_match:
                vals = vals_match.group(1)
                # central ? is the one closest to middle of ctx (the match of \?)
                # Count placeholders: split by comma, find first '?'
                slots = [s.strip() for s in vals.split(",")]
                for i, slot in enumerate(slots):
                    if "?" in slot and i < len(cols):
                        key = (table, cols[i].lower())
                        if key in columns:
                            # only return if single ? in this context values OR first ?
                            pass
                # More precise: find all ? in original values and map
                q_slots = [(i, cols[i]) for i, s in enumerate(slots) if "?" in s and i < len(cols)]
                if len(q_slots) == 1:
                    key = (table, q_slots[0][1].lower())
                    if key in columns:
                        return columns[key]

    if re.search(r"convert\s*\(\s*xml\s*,\s*\?", ctx_l, re.I):
        return "nvarchar(max)"
    if re.search(r"top\s*\(\s*\?", ctx_l, re.I):
        return "int"
    return None


def type_from_insert_slot(
    original: str, p_index: str, columns: dict[tuple[str, str], str]
) -> str | None:
    """Map VALUES (?, ?) slots to INSERT column types for the p_index-th ? overall."""
    # Build list of (table, col) for every ? that sits in an INSERT VALUES list
    mapping: dict[int, tuple[str, str]] = {}
    q = 0
    for im in re.finditer(
        r"insert\s+into\s+(?:dbo\.)?(\w+)\s*\(([^)]+)\)\s*values\s*\(([^)]+)\)",
        original,
        re.I | re.S,
    ):
        table = im.group(1).lower()
        cols = [c.strip().strip("[]").lower() for c in im.group(2).split(",")]
        # Find ? positions inside this VALUES relative to full original indices
        values_abs_start = im.start(3)
        values_sql = im.group(3)
        slot = 0
        for vm in re.finditer(r"\?", values_sql):
            # global index of this ?
            abs_pos = values_abs_start + vm.start()
            # count which global ?
            global_idx = original[: abs_pos + 1].count("?")
            if slot < len(cols):
                mapping[global_idx] = (table, cols[slot])
            slot += 1
            # advance slot per comma-separated field: actually each ? is one field
    idx = int(p_index[2:])
    if idx in mapping:
        key = mapping[idx]
        return columns.get(key)
    return None


def type_from_update_set(
    original: str, p_index: str, columns: dict[tuple[str, str], str]
) -> str | None:
    q = 0
    for m in re.finditer(r"\?", original):
        q += 1
        if q != int(p_index[2:]):
            continue
        left = original[max(0, m.start() - 120) : m.start()]
        um = re.search(
            r"update\s+(?:dbo\.)?(\w+)[\s\S]*?\bset\b[\s\S]*?\b(\w+)\s*=\s*$",
            left,
            re.I,
        )
        if um:
            return columns.get((um.group(1).lower(), um.group(2).lower()))
        sm = re.search(r"\b(\w+)\s*=\s*$", left, re.I)
        wm = re.search(r"update\s+(?:dbo\.)?(\w+)", left, re.I)
        if sm and wm:
            return columns.get((wm.group(1).lower(), sm.group(1).lower()))
        wm2 = re.search(r"where\s+(\w+)\s*=\s*$", left, re.I)
        if wm2:
            tm = re.search(r"(?:update|from|join)\s+(?:dbo\.)?(\w+)", left, re.I)
            if tm:
                return columns.get((tm.group(1).lower(), wm2.group(1).lower()))
    return None


def retype_file(path: Path, columns: dict, cursor) -> list[tuple]:
    text = path.read_text(encoding="utf-8")
    module = path.parent.name
    match = PARAM_HEADER_RE.search(text)
    if not match:
        return []
    header, sp_name, params_block, with_as = match.group(1), match.group(2), match.group(3), match.group(4)
    stem = stem_from_sp(sp_name, module)
    original = git_show(f"app/modules/{module}/queries/{stem}.sql") if stem else None
    declare_types = parse_original_declares(original) if original else {}
    contexts = placeholder_contexts(original) if original else {}

    # pass-through legacy EXEC (not our SP_)
    legacy_types = None
    for em in re.finditer(r"EXEC\s+dbo\.(\w+)", text, re.I):
        name = em.group(1)
        if name.upper().startswith("SP_") and name.upper() != "SP_GET_FACTURAS_CLIENTE_COMPLETE":
            continue
        try:
            legacy_types = load_legacy_params(cursor, name)
        except Exception:
            legacy_types = None
        break

    if sp_name == "SP_Inv_CompleteInvoice":
        declare_types = {1: "int", 2: "int", 3: "int"}
        try:
            inner = load_legacy_params(cursor, "SP_GET_FACTURAS_CLIENTE_COMPLETE")
            for i, typ in enumerate(inner, start=4):
                declare_types[i] = typ
        except Exception:
            pass

    body = text[match.end():]
    changes = []

    def repl(m: re.Match) -> str:
        name, old, null = m.group(1), " ".join(m.group(2).split()), m.group(3) or ""
        idx = int(name[2:])
        source = None
        new_type = None

        if idx in declare_types:
            new_type, source = declare_types[idx], "DECLARE/original"
        elif original:
            t = type_from_insert_slot(original, name, columns)
            if t:
                new_type, source = t, "INSERT-slot"
            else:
                t = type_from_update_set(original, name, columns)
                if t:
                    new_type, source = t, "UPDATE/WHERE"
                else:
                    t = type_from_context(contexts.get(idx, ""), columns)
                    if t:
                        new_type, source = t, "context"
        if new_type is None and legacy_types and sp_name != "SP_Inv_CompleteInvoice":
            if re.search(r"EXEC\s+dbo\.\w+", body, re.I) and not re.search(
                r"\b(SELECT|INSERT|UPDATE|DELETE)\b", body, re.I
            ):
                if 0 <= idx - 1 < len(legacy_types):
                    new_type, source = legacy_types[idx - 1], "sys.parameters"

        if new_type is None:
            if re.search(rf"TOP\s*\(\s*CAST\s*\(\s*{name}\s+AS\s+int", body, re.I):
                new_type, source = "int", "TOP-cast"
            elif re.search(
                rf"CONVERT\s*\(\s*XML\s*,\s*CONVERT\s*\(\s*nvarchar\s*\(\s*max\s*\)\s*,\s*{name}",
                body,
                re.I,
            ):
                new_type, source = "nvarchar(max)", "XML-text"

        if new_type is None:
            raise RuntimeError(
                f"Tipo indeterminado para {sp_name}.{name}: sin DECLARE/columna/"
                f"sys.parameters/contexto. No hay fallback nvarchar(4000)."
            )

        if old.lower().replace(" ", "") != new_type.lower().replace(" ", ""):
            changes.append((sp_name, name, old, new_type, source))
        return f"{name} {new_type}{null}"

    new_params = P_PARAM_RE.sub(repl, params_block)
    new_text = text[: match.start()] + header + new_params + with_as + body
    if changes:
        path.write_text(new_text, encoding="utf-8", newline="\n")
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_tls_options(parser)
    args = parser.parse_args()
    user, password = require()
    verify = not accept_exception(args)

    all_changes = []
    with closing(odbc_connect(18, user, password, None, verify=verify)) as conn:
        conn.timeout = 60
        with closing(conn.cursor()) as cursor:
            columns = load_columns(cursor)
            print("ConfiguracionCapturador.Valor=", columns.get(("configuracioncapturador", "valor")))
            for module in ("license", "shift", "invoice"):
                for path in sorted((PROCS / module).glob("*.sql")):
                    all_changes.extend(retype_file(path, columns, cursor))

    print(f"params changed: {len(all_changes)}")
    for row in all_changes[:60]:
        print(f"{row[0]} {row[1]}: {row[2]} -> {row[3]} ({row[4]})")
    if len(all_changes) > 60:
        print(f"... +{len(all_changes)-60}")
    fb = [r for r in all_changes if r[4] == "fallback"]
    if fb:
        raise SystemExit(f"fallback residual prohibido: {fb[:10]}")
    print("fallback remaining in this pass: 0")
    # remaining nvarchar(max) in files
    nmax = 0
    for p in (PROCS / "license").glob("*.sql"):
        nmax += len(re.findall(r"@p\d+\s+nvarchar\(max\)", p.read_text(encoding="utf-8"), re.I))
    for p in (PROCS / "shift").glob("*.sql"):
        nmax += len(re.findall(r"@p\d+\s+nvarchar\(max\)", p.read_text(encoding="utf-8"), re.I))
    for p in (PROCS / "invoice").glob("*.sql"):
        nmax += len(re.findall(r"@p\d+\s+nvarchar\(max\)", p.read_text(encoding="utf-8"), re.I))
    print(f"remaining @p nvarchar(max) declarations: {nmax}")


if __name__ == "__main__":
    main()
