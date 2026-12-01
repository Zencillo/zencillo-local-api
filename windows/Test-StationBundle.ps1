[CmdletBinding()]
param([string]$Bundle = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Bundle).Path
$manifestPath = Join-Path $root 'bundle-manifest.json'
$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$expected = @{}
foreach ($entry in $manifest.files) { $expected[$entry.path] = $true }
$items = @(Get-ChildItem -LiteralPath $root -File -Recurse -Force)
$actual = @{}
foreach ($item in $items) {
    if ($item.FullName -eq $manifestPath) { continue }
    $relative = $item.FullName.Substring($root.Length+1).Replace('\','/')
    # Configuración local colocada por el técnico; nunca pertenece al paquete firmado.
    if ($relative -eq 'AUTOMATIZACION.security_zen') { continue }
    # Archivos creados por la instalación/ejecución en la misma carpeta. Solo se
    # excluyen cuando no forman parte del manifiesto distribuido.
    $generated = $relative -in @(
        'service.json', 'jwt.dpapi', 'legacy-sql-key.dpapi',
        'ZencilloLocalApi.exe', 'ZencilloLocalApi.xml'
    ) -or $relative.StartsWith('log/')
    if ($generated -and !$expected.ContainsKey($relative)) { continue }
    $actual[$relative] = $item
}
if ($manifest.format -ne 1) {
    throw 'El contenido del paquete difiere del manifiesto.'
}
foreach ($entry in $manifest.files) {
    $item = $actual[$entry.path]
    if (!$item -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        $item.Length -ne $entry.bytes -or
        (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash -ne $entry.sha256) {
        throw "Archivo faltante o alterado: $($entry.path)"
    }
    $actual.Remove($entry.path)
}
# Una extracción sobre la instalación puede dejar archivos de una versión
# anterior. No forman parte del paquete validado y Stage-Files nunca los copia.
'Integridad local del paquete verificada.'
