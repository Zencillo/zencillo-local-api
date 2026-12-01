$dist = 'C:\dev\zencillo_local_api\dist\ZencilloLocalApi-http-win-x64-20261130-103257'
$out = 'C:\dev\zencillo_local_api\.dart_tool_diag_find.txt'
$lines = New-Object System.Collections.Generic.List[string]
try {
  icacls $dist /grant 'BUILTIN\Users:(OI)(CI)(M)' | Out-Null
  foreach ($n in (Get-ChildItem $dist\runtime -Force | Select-Object -ExpandProperty Name)) { [void]$lines.Add($n) }
  [void]$lines.Add('---')
  Get-ChildItem $dist\runtime -Recurse -Filter 'station_service.py' -ErrorAction SilentlyContinue | ForEach-Object { [void]$lines.Add($_.FullName) }
  Get-ChildItem $dist\runtime -Recurse -Filter 'security_zen.py' -ErrorAction SilentlyContinue | ForEach-Object { [void]$lines.Add($_.FullName) }
  Get-ChildItem $dist\runtime -Recurse -Filter 'install_station_sql.py' -ErrorAction SilentlyContinue | ForEach-Object { [void]$lines.Add($_.FullName) }
} catch {
  [void]$lines.Add($_.Exception.Message)
}
$lines | Set-Content -LiteralPath $out -Encoding UTF8
