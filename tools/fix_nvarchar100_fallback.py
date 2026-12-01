"""Corrige solo parámetros nvarchar(100) de fallback con tipos justificados.

Fuentes: INFORMATION_SCHEMA (DEMO), sys.parameters de SP legados, originales de329bd.
Falla si algún nvarchar(100) no tiene fuente.
"""
from __future__ import annotations

import argparse
import json
import re
from contextlib import closing
from pathlib import Path

from tools.compare_sql_clients import odbc_connect
from tools.demo_config import accept_exception, add_tls_options, require

ROOT = Path(__file__).resolve().parents[1]
PROCS = ROOT / "sql" / "procedures"

HEADER_RE = re.compile(
    r"(CREATE\s+OR\s+ALTER\s+PROCEDURE\s+dbo\.(\w+)\s*)(.*?)(\nWITH\s+ENCRYPTION\s*\nAS\b)",
    re.I | re.S,
)

# (proc, param) -> (sql_type, source)
# Solo entradas para parámetros que hoy son nvarchar(100) de fallback.
FIXES: dict[tuple[str, str], tuple[str, str]] = {
    # --- Prioridad: OpenShift / OpenZeta ---
    ("SP_Shift_OpenShift", "@p1"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.FechaZeta"),
    ("SP_Shift_OpenShift", "@p2"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Isla"),
    ("SP_Shift_OpenShift", "@p3"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Fecha"),
    ("SP_Shift_OpenShift", "@p4"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.HoraApertura"),
    ("SP_Shift_OpenShift", "@p5"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.HoraCierre"),
    ("SP_Shift_OpenShift", "@p6"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.Abierto"),
    ("SP_Shift_OpenShift", "@p7"): ("varchar(50)", "INFORMATION_SCHEMA.TurnoEmpleado.Identificacion"),
    ("SP_Shift_OpenShift", "@p8"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoApertura"),
    ("SP_Shift_OpenShift", "@p9"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoCierre"),
    ("SP_Shift_OpenShift", "@p12"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoLecturasIniciales"),
    ("SP_Shift_OpenShift", "@p13"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoLecturasFinales"),
    ("SP_Shift_OpenShift", "@p14"): ("bit", "INFORMATION_SCHEMA.TurnoEmpleado.SincronizoTotalOperaciones"),
    ("SP_Shift_OpenShift", "@p15"): ("varchar(200)", "INFORMATION_SCHEMA.TurnoEmpleado.Empleado"),
    ("SP_Shift_OpenShift", "@p16"): ("varchar(50)", "INFORMATION_SCHEMA.TurnoEmpleado.ContrasenaEmpleado"),
    ("SP_Shift_OpenShift", "@p17"): ("nvarchar(max)", "INFORMATION_SCHEMA.TurnoEmpleado.XMLApertura"),
    ("SP_Shift_OpenZeta", "@p1"): ("int", "INFORMATION_SCHEMA.JornadaZeta.Fecha"),
    ("SP_Shift_OpenZeta", "@p2"): ("int", "INFORMATION_SCHEMA.JornadaZeta.HoraApertura"),
    ("SP_Shift_OpenZeta", "@p3"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.Abierta"),
    ("SP_Shift_OpenZeta", "@p4"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoApertura"),
    ("SP_Shift_OpenZeta", "@p5"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoCierre"),
    ("SP_Shift_OpenZeta", "@p6"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoLecturasIniciales"),
    ("SP_Shift_OpenZeta", "@p7"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoLecturasFinales"),
    ("SP_Shift_OpenZeta", "@p8"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.SincronizoTotalOperaciones"),
    ("SP_Shift_OpenZeta", "@p9"): ("varchar(150)", "INFORMATION_SCHEMA.JornadaZeta.Empleado"),
    ("SP_Shift_OpenZeta", "@p10"): ("varchar(50)", "INFORMATION_SCHEMA.JornadaZeta.ContrasenaEmpleado"),
    ("SP_Shift_OpenZeta", "@p11"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.ManejaConsola"),
    ("SP_Shift_OpenZeta", "@p12"): ("bit", "INFORMATION_SCHEMA.JornadaZeta.GuardaVariacion"),
    ("SP_Shift_OpenZeta", "@p13"): ("varchar(10)", "INFORMATION_SCHEMA.JornadaZeta.CodCapturadorApertura"),
    # shift misc
    ("SP_Shift_InsertShiftExpense", "@p1"): ("int", "INFORMATION_SCHEMA.gasto_turno.idcompania"),
    ("SP_Shift_InsertShiftExpense", "@p2"): ("int", "INFORMATION_SCHEMA.gasto_turno.idturno"),
    ("SP_Shift_InsertShiftExpense", "@p3"): ("int", "INFORMATION_SCHEMA.gasto_turno.idgastotipo"),
    ("SP_Shift_InsertShiftExpense", "@p4"): ("decimal(17,7)", "INFORMATION_SCHEMA.gasto_turno.valor"),
    ("SP_Shift_InsertShiftExpense", "@p5"): ("varchar(2000)", "INFORMATION_SCHEMA.gasto_turno.descripcion"),
    ("SP_Shift_InsertShiftExpense", "@p6"): ("varchar(20)", "INFORMATION_SCHEMA.gasto_turno.numerofactura"),
    ("SP_Shift_InsertShiftExpense", "@p7"): ("bit", "INFORMATION_SCHEMA.gasto_turno.sincronizado"),
    ("SP_Shift_InvoiceCount", "@p1"): ("int", "INFORMATION_SCHEMA.FacturaCliente.IdTurno"),
    ("SP_Shift_ShiftsByZeta", "@p4"): ("int", "de329bd shifts_by_zeta.sql: (? = 0 OR Abierto = 1)"),
    # license
    ("SP_Lic_CapturerAssignment", "@p1"): ("int", "INFORMATION_SCHEMA.CapturadorCaras.IdIsla"),
    ("SP_Lic_CapturerAssignment", "@p2"): ("int", "INFORMATION_SCHEMA.CapturadorCaras.NumeroCapturador"),
    ("SP_Lic_DeleteCertifierSetting", "@p1"): ("varchar(100)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Llave"),
    ("SP_Lic_PrintingSalePoint", "@p1"): ("int", "INFORMATION_SCHEMA.PuntoVentaImpresion.IdPuntoVenta"),
    ("SP_Lic_RefreshPayment", "@p2"): ("varchar(10)", "INFORMATION_SCHEMA.FormaPago.Codigo"),
    ("SP_Lic_ShiftStartup", "@p1"): ("int", "INFORMATION_SCHEMA.TurnoEmpleado.Isla"),
    ("SP_Lic_UpdateCapturerSetting", "@p1"): ("varchar(max)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Valor"),
    ("SP_Lic_UpdateCapturerSetting", "@p2"): ("varchar(100)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Llave"),
    ("SP_Lic_UpsertCapturerSetting", "@p1"): ("varchar(100)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Llave"),
    ("SP_Lic_UpsertCapturerSetting", "@p2"): ("varchar(max)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Valor"),
    ("SP_Lic_UpsertCapturerSetting", "@p3"): ("varchar(100)", "INFORMATION_SCHEMA.ConfiguracionCapturador.Llave"),
    # invoice
    ("SP_Inv_CompleteInvoice", "@p9"): ("nvarchar(100)", "sys.parameters.SP_GET_FACTURAS_CLIENTE_COMPLETE.@IdDocumento"),
    ("SP_Inv_CreditSaleXml", "@p1"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLFacturacion"),
    ("SP_Inv_CreditSaleXml", "@p2"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLFidelizacion"),
    ("SP_Inv_CreditSaleXml", "@p3"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVentaCupo.XMLConsolidacion"),
    ("SP_Inv_ExternalAuthorizationUpdate", "@p1"): ("int", "INFORMATION_SCHEMA.AutorizacionExterna.Process"),
    ("SP_Inv_ExternalAuthorizationUpdate", "@p2"): ("varchar(max)", "INFORMATION_SCHEMA.AutorizacionExterna.Mensaje"),
    ("SP_Inv_ExternalAuthorizationUpdate", "@p3"): ("int", "INFORMATION_SCHEMA.AutorizacionExterna.Autorizado"),
    ("SP_Inv_InsertCreditNote", "@p1"): ("varchar(15)", "INFORMATION_SCHEMA.NotaCredito.Prefijo"),
    ("SP_Inv_InsertCreditNote", "@p2"): ("varchar(50)", "INFORMATION_SCHEMA.NotaCredito.NumeroNotaCredito"),
    ("SP_Inv_InsertCreditNote", "@p3"): ("varchar(49)", "INFORMATION_SCHEMA.NotaCredito.NumeroAutorizacion"),
    ("SP_Inv_InsertPreset", "@p1"): ("decimal(18,7)", "INFORMATION_SCHEMA.HistorialPreset.Cantidad"),
    ("SP_Inv_InsertPreset", "@p2"): ("int", "INFORMATION_SCHEMA.HistorialPreset.Hora"),
    ("SP_Inv_InsertPreset", "@p3"): ("int", "INFORMATION_SCHEMA.HistorialPreset.Cara"),
    ("SP_Inv_InsertPreset", "@p4"): ("bit", "INFORMATION_SCHEMA.HistorialPreset.Tipo"),
    ("SP_Inv_InsertPreset", "@p5"): ("varchar(50)", "INFORMATION_SCHEMA.HistorialPreset.Producto"),
    ("SP_Inv_LoyaltyByInvoice", "@p2"): ("int", "de329bd loyalty_by_invoice.sql: (? = 0 OR Acumulado/Redimido)"),
    ("SP_Inv_SaleXml", "@p1"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLFacturacion"),
    ("SP_Inv_SaleXml", "@p2"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLFidelizacion"),
    ("SP_Inv_SaleXml", "@p3"): ("varchar(8000)", "INFORMATION_SCHEMA.ControlProcesosPorVenta.XMLConsolidacion"),
    ("SP_Inv_UpdateInventory", "@p1"): (
        "float",
        "Python InventoryUpdate.cantidad: float / Capturador double (no saldo int)",
    ),
    # bridge — columna homónima en FacturaClienteFidelizada (tabla MovimientoFidelizacion ausente)
    ("SP_Bridge_MovimientoFidelizacion", "@IdTransaccion"): (
        "varchar(50)",
        "INFORMATION_SCHEMA.FacturaClienteFidelizada.IdTransaccion (homólogo; MovimientoFidelizacion ausente en DEMO)",
    ),
}


def find_nv100() -> list[tuple[Path, str, str]]:
    hits = []
    for path in sorted(PROCS.rglob("SP_*.sql")):
        text = path.read_text(encoding="utf-8")
        m = HEADER_RE.search(text)
        if not m:
            continue
        sp = m.group(2)
        for pm in re.finditer(r"(@\w+)\s+nvarchar\(100\)(\s*=\s*NULL)?", m.group(3), re.I):
            hits.append((path, sp, pm.group(1)))
    return hits


def apply_fixes() -> list[dict]:
    hits = find_nv100()
    missing = [(sp, p) for _, sp, p in hits if (sp, p) not in FIXES]
    if missing:
        raise SystemExit(
            "SIN TIPO JUSTIFICADO para:\n"
            + "\n".join(f"  {sp}.{p}" for sp, p in missing)
        )

    by_file: dict[Path, list[tuple[str, str]]] = {}
    for path, sp, param in hits:
        by_file.setdefault(path, []).append((sp, param))

    reports: list[dict] = []
    for path, items in by_file.items():
        text = path.read_text(encoding="utf-8")
        m = HEADER_RE.search(text)
        assert m
        block = m.group(3)
        sp_name = m.group(2)

        def repl(pm: re.Match) -> str:
            pname = pm.group(1)
            null = " = NULL" if re.search(r"=\s*NULL", pm.group(0), re.I) else ""
            key = (sp_name, pname)
            if key not in FIXES:
                return pm.group(0)
            typ, src = FIXES[key]
            reports.append(
                {
                    "proc": sp_name,
                    "param": pname,
                    "before": "nvarchar(100)",
                    "after": typ,
                    "source": src,
                    "file": path.as_posix(),
                }
            )
            return f"{pname} {typ}{null}"

        new_block = re.sub(
            r"(@\w+)\s+nvarchar\(100\)(?:\s*=\s*NULL)?(?=,|\n|$)",
            repl,
            block,
            flags=re.I,
        )
        # nvarchar(100) solo permitido si la fuente lo justifica explícitamente
        for pm in re.finditer(r"(@\w+)\s+nvarchar\(100\)", new_block, re.I):
            key = (sp_name, pm.group(1))
            typ, src = FIXES.get(key, (None, ""))
            if typ and typ.lower() == "nvarchar(100)" and (
                src.startswith("sys.parameters.") or src.startswith("INFORMATION_SCHEMA.")
            ):
                continue
            raise SystemExit(
                f"nvarchar(100) sin justificación en {sp_name}.{pm.group(1)} "
                f"(fix={typ!r} src={src!r})"
            )
        path.write_text(
            text[: m.start()] + m.group(1) + new_block + m.group(4) + text[m.end() :],
            encoding="utf-8",
            newline="\n",
        )
        print(f"OK {path.relative_to(ROOT)} ({len(items)} params)")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_tls_options(parser)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    # Optional live verify of FIXES against DEMO schema for INFORMATION_SCHEMA sources
    user, password = require()
    verify = not accept_exception(args)
    with closing(odbc_connect(18, user, password, None, verify=verify)) as conn:
        with closing(conn.cursor()) as cur:
            cur.execute(
                """
                SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE,
                       CHARACTER_MAXIMUM_LENGTH, NUMERIC_PRECISION, NUMERIC_SCALE
                FROM INFORMATION_SCHEMA.COLUMNS
                """
            )
            cols = {}
            for table, col, dtype, charlen, prec, scale in cur.fetchall():
                d = dtype.lower()
                if d in {"varchar", "nvarchar", "char", "nchar", "varbinary"}:
                    typ = f"{d}(max)" if charlen is None or int(charlen) < 0 else f"{d}({int(charlen)})"
                elif d in {"decimal", "numeric"}:
                    typ = f"{d}({int(prec)},{int(scale)})"
                else:
                    typ = d
                cols[(table.lower(), col.lower())] = typ
            cur.execute(
                """
                SELECT TYPE_NAME(user_type_id), max_length
                FROM sys.parameters
                WHERE object_id = OBJECT_ID('dbo.SP_GET_FACTURAS_CLIENTE_COMPLETE')
                  AND name = '@IdDocumento'
                """
            )
            row = cur.fetchone()
            if row:
                t, ml = row[0].lower(), int(row[1])
                # sys.parameters.max_length is bytes for nvarchar
                expect = f"{t}(max)" if ml == -1 else f"{t}({ml // (2 if t.startswith('n') else 1)})"
                got = FIXES[("SP_Inv_CompleteInvoice", "@p9")][0]
                if got.lower() != expect.lower():
                    raise SystemExit(f"CompleteInvoice @p9 mismatch: fix={got} demo={expect}")

            # Validate INFORMATION_SCHEMA.* sources (exact table.column)
            for (sp, param), (typ, src) in FIXES.items():
                if not src.startswith("INFORMATION_SCHEMA."):
                    continue
                base = src.split(" (")[0]
                parts = base.split(".")
                if len(parts) != 3:
                    continue
                _, table, col = parts
                key = (table.lower(), col.lower())
                if key not in cols:
                    raise SystemExit(f"Columna DEMO ausente para {sp}.{param}: {src}")
                if cols[key].lower() != typ.lower():
                    raise SystemExit(
                        f"Tipo DEMO diverge para {sp}.{param}: fix={typ} schema={cols[key]} ({src})"
                    )
            n_is = sum(1 for _, s in FIXES.values() if s.startswith("INFORMATION_SCHEMA"))
            print(f"DEMO schema check OK for {n_is} INFORMATION_SCHEMA sources")

    hits = find_nv100()
    print(f"nvarchar(100) pendientes: {len(hits)} en {len({h[1] for h in hits})} procs")
    if args.check_only:
        return
    reports = apply_fixes()
    out = ROOT / "tools" / "_nvarchar100_fix_report.json"
    out.write_text(json.dumps(reports, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ROOT / "tools" / "_nvarchar100_fix_report.md"
    lines = [
        "| Procedimiento | Parámetro | Antes | Después | Fuente |",
        "|---|---|---|---|---|",
    ]
    for r in reports:
        lines.append(
            f"| {r['proc']} | `{r['param']}` | {r['before']} | **{r['after']}** | {r['source']} |"
        )
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Firmas esperadas (para test automático): solo procs tocados
    expected: dict[str, dict[str, str]] = {}
    for path in {Path(r["file"]) for r in reports}:
        text = path.read_text(encoding="utf-8")
        m = HEADER_RE.search(text)
        if not m:
            continue
        sp = m.group(2)
        expected[sp] = {}
        for pm in re.finditer(
            r"(@\w+)\s+([a-zA-Z0-9_]+(?:\s*\([^)]*\))?)",
            m.group(3),
            re.I,
        ):
            expected[sp][pm.group(1)] = re.sub(r"\s+", "", pm.group(2).lower())
    sig_path = ROOT / "tools" / "expected_sp_param_types.json"
    # merge with existing if present
    if sig_path.exists():
        prev = json.loads(sig_path.read_text(encoding="utf-8"))
        prev.update(expected)
        expected = prev
    # attach sources for justified nvarchar(100)
    meta = {
        "signatures": expected,
        "justified_nvarchar100": {
            f"{sp}.{param}": src
            for (sp, param), (typ, src) in FIXES.items()
            if typ.lower() == "nvarchar(100)"
        },
    }
    sig_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    unjustified = []
    for path, sp, param in find_nv100():
        key = f"{sp}.{param}"
        if key not in meta["justified_nvarchar100"]:
            unjustified.append(key)
    if unjustified:
        raise SystemExit(f"nvarchar(100) injustificados: {unjustified}")
    print(f"corregidos={len(reports)} reporte={md} firmas={sig_path}")


if __name__ == "__main__":
    main()
