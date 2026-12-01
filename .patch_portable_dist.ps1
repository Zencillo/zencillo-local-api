$ErrorActionPreference = 'Stop'
$src = 'C:\dev\zencillo_local_api'
$dist = Get-ChildItem (Join-Path $src 'dist') -Directory |
  Where-Object { $_.Name -like 'ZencilloLocalApi-http-win-x64-*' } |
  Sort-Object LastWriteTime -Descending |
  Select-Object -First 1
if (!$dist) { throw 'No hay paquete dist HTTP.' }
$root = $dist.FullName
$out = Join-Path $src '.patch_portable_dist.txt'
$lines = New-Object System.Collections.Generic.List[string]
[void]$lines.Add("dist=$root")

# Restaurar acceso al paquete portable (Protect-Folder previo).
icacls $root /inheritance:e | Out-Null
icacls $root /grant 'BUILTIN\Users:(OI)(CI)(M)' 'BUILTIN\Administrators:(OI)(CI)(F)' 'NT AUTHORITY\SYSTEM:(OI)(CI)(F)' | Out-Null
[void]$lines.Add('acl restored')

Copy-Item (Join-Path $src 'windows\Manage-StationService.ps1') (Join-Path $root 'Manage-StationService.ps1') -Force
[void]$lines.Add('Manage-StationService synced')

$targets = @(
  @{ Rel = 'app\station_service.py'; Name = 'station_service.py' },
  @{ Rel = 'app\core\security_zen.py'; Name = 'security_zen.py' },
  @{ Rel = 'app\install_station_sql.py'; Name = 'install_station_sql.py' }
)
$hits = Get-ChildItem (Join-Path $root 'runtime') -Recurse -Filter 'station_service.py' -ErrorAction SilentlyContinue
foreach ($hit in $hits) {
  $appRoot = $hit.Directory.FullName
  [void]$lines.Add("appRoot=$appRoot")
  Copy-Item (Join-Path $src 'app\station_service.py') (Join-Path $appRoot 'station_service.py') -Force
  $core = Join-Path $appRoot 'core'
  if (Test-Path $core) {
    Copy-Item (Join-Path $src 'app\core\security_zen.py') (Join-Path $core 'security_zen.py') -Force
  }
  Copy-Item (Join-Path $src 'app\install_station_sql.py') (Join-Path $appRoot 'install_station_sql.py') -Force
  [void]$lines.Add('python modules patched')
}

# Validar perfil SQL antes de que el técnico reinstale.
$py = Join-Path $root 'runtime\python.exe'
$cfg = Join-Path $root 'service.json'
if (!(Test-Path $cfg)) { '{}' | Set-Content -LiteralPath $cfg -Encoding UTF8 }
Push-Location $root
try {
  $check = & $py -I -m app.station_service --config $cfg --check 2>&1 | Out-String
  [void]$lines.Add("check=$check")
  [void]$lines.Add("checkExit=$LASTEXITCODE")
} finally {
  Pop-Location
}

$lines | Set-Content -LiteralPath $out -Encoding UTF8
