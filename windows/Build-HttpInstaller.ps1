[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project '.venv\Scripts\python.exe'
$pyproject = Join-Path $project 'pyproject.toml'
$base = 'C:\dev\capturador_mobile\.dart_tool\local-api-phase10'
$source = Join-Path $base 'extraido-fase12-r1'
$wheelhouse = Join-Path $base 'wheels'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$stage = Join-Path $base "stage-http-$stamp"
$finalDestination = Join-Path $project 'dist\ZencilloLocalApiInstaller.exe'
$destination = Join-Path $base "package-http-$stamp"
$embeddedPython = Join-Path $base "python-embed-x64-$stamp.zip"

$content = Get-Content -LiteralPath $pyproject -Raw
if ($content -notmatch '(?m)^version\s*=\s*"(\d+)\.(\d+)\.(\d+)"') { throw 'Versión de Local API inválida.' }
$version = "$($Matches[1]).$($Matches[2]).$([int]$Matches[3] + 1)"
$content = [regex]::Replace($content, '(?m)^version\s*=\s*"\d+\.\d+\.\d+"', "version = `"$version`"", 1)
[IO.File]::WriteAllText($pyproject, $content, [Text.UTF8Encoding]::new($false))

foreach ($path in @(
    $python,
    (Join-Path $source 'runtime\python312.zip'),
    (Join-Path $source 'WinSW.exe'),
    (Join-Path $source 'WinSW-License.txt'),
    (Join-Path $source 'importer\CapturadorWindows.exe'),
    (Join-Path $source 'msodbcsql.msi')
)) {
    if (!(Test-Path -LiteralPath $path)) { throw "Falta insumo offline: $path" }
}

& (Join-Path $PSScriptRoot 'Build-StationWheelhouse.ps1') `
    -BuildPython $python -Wheelhouse $wheelhouse -StagingDirectory $stage

# El paquete anterior conserva CPython ya extraído. Build-StationBundle
# requiere el ZIP embebible completo, no runtime\python312.zip (que solo
# contiene la librería estándar).
Compress-Archive -Path (Join-Path $source 'runtime\*') -DestinationPath $embeddedPython -CompressionLevel Optimal
$pythonZip = $embeddedPython
$winsw = Join-Path $source 'WinSW.exe'
& (Join-Path $PSScriptRoot 'Build-StationBundle.ps1') `
    -Destination $destination `
    -PythonZip $pythonZip `
    -PythonZipHash (Get-FileHash -LiteralPath $pythonZip -Algorithm SHA256).Hash `
    -Wheelhouse $wheelhouse `
    -WinSW $winsw `
    -WinSWHash (Get-FileHash -LiteralPath $winsw -Algorithm SHA256).Hash `
    -WinSWLicense (Join-Path $source 'WinSW-License.txt') `
    -ImporterBuild (Join-Path $source 'importer') `
    -OdbcMsi (Join-Path $source 'msodbcsql.msi') `
    -BuildPython $python

# El instalador HTTP actual lee AUTOMATIZACION.security_zen directamente.
# No distribuye el importador legado ni lanzadores auxiliares visibles.
Remove-Item -LiteralPath (Join-Path $destination 'importer') -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath (Join-Path $destination 'Administrador Local API.cmd') -Force -ErrorAction SilentlyContinue

$guiBuild = Join-Path $project "build\installer-gui-$stamp"
$guiSpec = Join-Path $project "build\installer-gui-spec-$stamp"
$guiDist = Join-Path $project "build\installer-gui-dist-$stamp"
$capturador = 'C:\dev\capturador_mobile'
$appIcon = Join-Path $capturador 'windows\runner\resources\app_icon.ico'
$appLogo = Join-Path $capturador 'assets\images\logo.png'
if (!(Test-Path -LiteralPath $appIcon) -or !(Test-Path -LiteralPath $appLogo)) {
    throw 'No se encontraron el icono y logo de Capturador.'
}
$entries = @(Get-ChildItem -LiteralPath $destination -Recurse -File -Force |
    Where-Object Name -ne 'bundle-manifest.json' |
    Sort-Object FullName | ForEach-Object {
    [ordered]@{path=$_.FullName.Substring($destination.Length+1).Replace('\','/');bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash}
})
[ordered]@{format=1;files=$entries} | ConvertTo-Json -Depth 5 |
    Set-Content -LiteralPath (Join-Path $destination 'bundle-manifest.json') -Encoding UTF8

& $python -m PyInstaller --noconfirm --clean --onefile --windowed --uac-admin `
    --name ZencilloLocalApiInstaller --icon $appIcon `
    --add-data "$appIcon;assets" --add-data "$appLogo;assets" `
    --add-data "$destination;bundle" `
    --distpath $guiDist `
    --workpath $guiBuild --specpath $guiSpec `
    (Join-Path $project 'app\installer_gui.py')
if ($LASTEXITCODE -ne 0) { throw 'No se pudo compilar ZencilloLocalApiInstaller.exe.' }
Copy-Item -LiteralPath (Join-Path $guiDist 'ZencilloLocalApiInstaller.exe') `
    -Destination $finalDestination -Force

Write-Host "Versión Local API: $version"
Write-Host "Instalador único creado: $finalDestination"
Write-Host "Ejecute: $finalDestination"
