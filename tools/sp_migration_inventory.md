# Inventario migración SP (Local API)

Base de consultas originales: commit `de329bd` (`success v1`).  
Nota: `4228658` solo contiene README; no incluye queries.

Instalación: `tools/install_all_procedures_demo.py` recorre `sql/procedures/**/*.sql` (sin consolidado).  
Todos los SP nuevos usan `WITH ENCRYPTION`.  
Motor DEMO verificado: SQL Server 2025 (17.0.1000.7), `compatibility_level=100`.

## Tipado

Fuentes (prioridad): `INFORMATION_SCHEMA.COLUMNS`, `sys.parameters` (SP legados), `DECLARE`/CONVERT en originales `de329bd`, contratos Python (`invoice_station` → int).

Generadores:
- `tools/generate_module_sps.py` — heurística local (sin DEMO); no usa `nvarchar(max/4000)` genérico.
- `tools/regenerate_typed_sps.py` — tipado fino contra DEMO + originales.
- `tools/generate_bridge_sps.py` — Bridge con tipos nombrados.

Estado tipado:
- `nvarchar(4000)` fallback: **eliminado** (`regenerate_typed_sps.py`, `retype_generated_sps.py`, `generate_module_sps.py` fallan si no hay fuente).
- `nvarchar(100)` injustificado: **0** (solo `SP_Inv_CompleteInvoice.@p9` justificado).
- Contratos independientes (no leen `sql/procedures`): `tools/independent_sp_param_contracts.py`.
- Test: `tests/test_sp_param_types.py`.
- `SP_Inv_UpdateInventory.@p1`: **float** (Python `InventoryUpdate.cantidad: float` / Capturador double; no deducir de `saldo int`).

### 9 parámetros `nvarchar(max)` justificados

| Procedimiento | Parámetro | Fuente |
|---|---|---|
| SP_Inv_CompleteInvoice | `@p8` | sys.parameters.@IdsFacturaCliente |
| SP_Inv_Lines | `@p1` | CONVERT(XML, ?) ids |
| SP_Inv_LoyaltyByInvoice | `@p1` | CONVERT(XML, ?) ids |
| SP_Inv_PromotionsByInvoice | `@p1` | CONVERT(XML, ?) ids |
| SP_Inv_SalesByCodes | `@p1` | CONVERT(XML, ?) ids |
| SP_Shift_CloseShift | `@p2` | XMLCierre null-check |
| SP_Shift_CloseShift | `@p3` | TurnoEmpleado.XMLCierre |
| SP_Shift_OpenShift | `@p17` | TurnoEmpleado.XMLApertura |
| SP_Shift_OpenShifts | `@IslasCsv` | CSV variable de islas |

## Módulos

| Módulo | SP nuevos | Notas |
|---|---|---|
| article | 14 | tipados a mano / columnas DEMO |
| price | 2 | tipados a mano |
| client | 3 | tipados a mano + SP legados |
| dispatch | 2 | tipados a mano |
| license | 32 | regenerados tipados |
| shift | 33 | regenerados; OpenShifts CSV LIKE |
| invoice | 48 | regenerados tipados |
| bridge | 10 | tipos nombrados |

Total: **144** procedimientos.

## Operaciones / consulta / SP / parámetros (críticos)

| Operación | Consulta original (de329bd) | Procedimiento | Parámetros |
|---|---|---|---|
| ListarTiposVehiculo | `vehicle_types.sql` | `SP_TipoVehiculo` | `@Operacion=LIST` |
| ListarTiposGasto | `expense_types.sql` | `SP_GastoTipo` | `@Operacion=LIST` |
| ListarCombustibles | `fuels.sql` | `SP_Combustible` | (ninguno) |
| ListarConfiguracionRedondeo | `rounding.sql` | `SP_ConfiguracionRedondeo` | (ninguno) |
| ListarConfiguracionOperativaCapturador | `capturer_startup.sql` | `SP_Lic_CapturerStartup` | (ninguno) |
| GuardarConfiguracionEcuador | `upsert_ecuador_setting.sql` | `SP_Lic_UpsertEcuadorSetting` | `@p1 varchar(100)`, `@p2 varchar(max)` |
| ListarTurnosAbiertos | `open_shifts.sql` `Isla IN ({{ISLAS}})` | `SP_Shift_OpenShifts` | `@IslasCsv nvarchar(max)` (LIKE `,id,`) |
| CerrarTurnoEmpleado | `close_shift.sql` | `SP_Shift_CloseShift` | `@p1 int`, `@p2/@p3 nvarchar(max)`, `@p4..@p6 int` |
| ListarCashbacksTurno | `cashback_by_shift.sql` | `SP_Inv_CashbackByShift` | `@p1..@p5 int` (sentinels estación) |
| ConsultarDetallesFactura… | `lines.sql` | `SP_Inv_Lines` | `@p1 nvarchar(max)` XML, `@p2..@p4 int` |
| ConsultarFacturasClienteCompletas | `complete_invoice.sql` | `SP_Inv_CompleteInvoice` | ints + `@p8 nvarchar(max)` CSV + params legado |
| RegistrarHistorialPrecioManual | `insert_manual_price.sql` | `SP_ArticuloPrecioProgramadoManual` | INSERT tipado |
| ReemplazarSubsidiosEcuador | `delete/insert_subsidy.sql` | `SP_SubsidioEcuador` | DELETE + INSERT |
| InsertarMovimientoFidelizacion | UPSERT original `FacturaClienteFidelizada` | `SP_Bridge_MovimientoFidelizacion` | contrato original de Capturador |

## SP legados reutilizados (sin reimplementar)

Invoice: `spCashBack`, `spEvaluateDiscount`, `sp_InsertarActaEntrega`, `InvoiceFast`, `InvoiceFastConversion`, `FacturacionRDComplete`, `ActualizarDatosFacturaYCliente`, `spUpsertResolucion`, `GetCashBack`, `sp_ValorCanjeUltimaVenta`, `SP_GET_FACTURAS_CLIENTE_COMPLETE`  
Client: `sp_UpsertClienteOffLine`, `sp_UpsertClientePlacaOffLine`  
Bridge: `InsertarFormaPagoSiNoExiste`, `actualizarAcumuladoraFormaPago`, `sp_GuardarConfiguracionMediaNet`, `sp_InsertarFormaPagoDetalle(+Otros)`, `actualizarFacturaClienteYFormasPago`

## OpenShifts — equivalencia CSV

API: `",".join(str(int(v)) for v in islas)` → tokens enteros sin espacios.  
Filtro: `(N','+@IslasCsv+N',') LIKE (N'%,'+CAST(Isla AS nvarchar(20))+N',%')`  
Equivalente a `Isla IN (...)` para ese dominio (sin match parcial `1`⊂`12`).  
Motivo: `STRING_SPLIT` no existe en compat level 100 de DEMO.  
Verificado en DEMO: CSV == IN para isla real; guard anti-parcial OK.

## Corrección `nvarchar(100)` (69 params / 21 SPs)

Tabla completa: `tools/nvarchar100_fix_report.md` (antes → después → fuente).

Prioridad: `SP_Shift_OpenShift` / `SP_Shift_OpenZeta` tipados desde `TurnoEmpleado` / `JornadaZeta` (ints/bits/varchar/nvarchar(max) XML).

Único `nvarchar(100)` remanente justificado: `SP_Inv_CompleteInvoice.@p9` ← `sys.parameters.SP_GET_FACTURAS_CLIENTE_COMPLETE.@IdDocumento`.

`SP_Bridge_MovimientoFidelizacion` usa directamente los tipos y la lógica UPSERT de `FacturaClienteFidelizada` consumida por Capturador.

## Validación ejecutada

- Reinstall focal `SP_Inv_UpdateInventory` (`@p1 float`) + `WITH ENCRYPTION`.
- `tools/verify_update_inventory_xml_demo.py` DEMO (rollback):
  - UpdateInventory orig≡SP: `1`→50, `1.5`→49, `-0.25`→51, `0.0`→51 (saldo base 51).
  - SaleXml orig≡SP: `NULL`; len=8000; `8001` → error `22001` truncate en ambos.
- `tests/test_sp_param_types.py`: **5 passed** (contratos independientes).

## No verificado / limitaciones

- Operaciones fiscales reales / cobros / `InvoiceFast*` / `FacturacionRDComplete` / `spCashBack` de producción: **no ejecutados** (restricción).
- Tabla `AuditoriaContingencia`: **ausente en DEMO** → LIST/INSERT SKIP.
- TLS con validación de certificado: falla en DEMO (cadena no confiable); conexión con excepción DEMO autorizada.
- Parámetros cuyo tipo no pudo determinarse en este hallazgo: **ninguno** (los 69 tienen fuente).
