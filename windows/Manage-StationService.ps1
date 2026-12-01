[CmdletBinding(SupportsShouldProcess, ConfirmImpact='Medium')]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Setup','SetupSimple','Prepare','Import','Receive','Install','Update','Uninstall','Start','Stop','Status')]
    [string]$Action,
    [string]$Bundle,
    [string]$WinSWHash,
    [string]$Station,
    [string]$Listen,
    [string]$DnsName,
    [ValidateRange(1,65535)][int]$Port = 8765,
    [string]$LanSubnet,
    [string]$Certificate,
    [string]$PrivateKey,
    [string]$DevicesFile,
    [string]$SecurityZenFile,
    [string]$CapturadorDatabase,
    [string]$ImportSourceIp,
    [string]$ConfirmStation,
    [ValidateRange(1,65535)][int]$ImportPort = 8766,
    [switch]$ReplaceSql,
    [switch]$AcceptOdbcLicense,
    [switch]$Apply
)

$ErrorActionPreference = 'Stop'
$service = 'ZencilloLocalApi'
$principal = "NT SERVICE\$service"
$binary = Join-Path $env:ProgramFiles $service
$data = $binary
$config = Join-Path $data 'service.json'
$logs = Join-Path $data 'log'
$wrapper = Join-Path $binary "$service.exe"
$wrapperConfig = Join-Path $binary "$service.xml"
$python = Join-Path $binary 'runtime\python.exe'
$rule = "$service-HTTPS"
$registered = Get-Service -Name $service -ErrorAction SilentlyContinue

if ($Action -eq 'Status') {
    if (!$registered) { 'Servicio no registrado.' } else { $registered | Select-Object Name, Status, StartType }
    return
}
if (!$Apply -or !$PSCmdlet.ShouldProcess("$Service de esta estación", $Action)) {
    "Vista previa $Action. No se aplicaron cambios. Use -Apply para ejecutar."
    return
}
if (!(New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Ejecute el instalador elevado.'
}

function Invoke-Native([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Falló $([IO.Path]::GetFileName($Executable)) (código $LASTEXITCODE)." }
}

function Get-SqlServerOdbcDriver {
    $registry = 'HKLM:\SOFTWARE\ODBC\ODBCINST.INI\ODBC Drivers'
    $installed = Get-ItemProperty -LiteralPath $registry -ErrorAction SilentlyContinue
    if (!$installed) { return $null }
    foreach ($name in @(
        'ODBC Driver 18 for SQL Server',
        'ODBC Driver 17 for SQL Server',
        'ODBC Driver 13.1 for SQL Server',
        'ODBC Driver 13 for SQL Server',
        'SQL Server Native Client 11.0',
        'SQL Server'
    )) {
        $property = $installed.PSObject.Properties[$name]
        if ($null -ne $property -and $property.Value) {
            return $name
        }
    }
    return $null
}

function Ensure-SqlServerOdbcDriver([string]$BundlePath) {
    $driver = Get-SqlServerOdbcDriver
    if ($driver) { return $driver }
    $odbc = Join-Path $BundlePath 'msodbcsql.msi'
    if (!(Test-Path -LiteralPath $odbc -PathType Leaf)) {
        throw 'No hay un controlador ODBC compatible ni instalador embebido.'
    }
    $signature = Get-AuthenticodeSignature -LiteralPath $odbc
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch '(?:^|,\s*)O=Microsoft Corporation(?:,|$)') {
        throw 'El instalador ODBC embebido no tiene una firma válida de Microsoft.'
    }
    $process = Start-Process -FilePath msiexec.exe `
        -ArgumentList "/i `"$odbc`" /qn /norestart IACCEPTMSODBCSQLLICENSETERMS=YES" `
        -Wait -PassThru -WindowStyle Hidden
    if ($process.ExitCode -eq 3010) { throw 'Reinicie Windows para completar la instalación de ODBC.' }
    if ($process.ExitCode -ne 0) { throw "Falló la instalación de ODBC ($($process.ExitCode))." }
    $driver = Get-SqlServerOdbcDriver
    if (!$driver) { throw 'ODBC se instaló, pero Windows no registró un driver SQL Server compatible.' }
    return $driver
}

function Protect-Folder([string]$Path, [string]$ServiceAccess) {
    if ((Get-Item -LiteralPath $Path).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Se rechaza una ruta de instalación redirigida.'
    }
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetAccessRuleProtection($true,$false)
    $administrators = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $acl.SetOwner($administrators)
    foreach ($sid in @($administrators, $system)) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
            $sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
    }
    if ($ServiceAccess) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
            $principal, $ServiceAccess,'ContainerInherit,ObjectInherit','None','Allow'))
    }
    Set-Acl -LiteralPath $Path -AclObject $acl
}

function Stage-Files([string]$Destination) {
    if (!$Bundle -or !$WinSWHash -or $WinSWHash -notmatch '^[a-fA-F0-9]{64}$') {
        throw 'Indique el paquete y el SHA-256 confiable de WinSW.'
    }
    & (Join-Path $PSScriptRoot 'Test-StationBundle.ps1') -Bundle $Bundle
    $binarySource = Join-Path $Bundle 'WinSW.exe'
    if ((Get-FileHash -LiteralPath $binarySource -Algorithm SHA256).Hash -ne $WinSWHash) {
        throw 'El hash de WinSW no coincide.'
    }
    $manifest = Get-Content -LiteralPath (Join-Path $Bundle 'bundle-manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($entry in $manifest.files) {
        $relative = [string]$entry.path
        if (!$relative.StartsWith('runtime/') -and !$relative.StartsWith('importer/') -and $relative -ne 'WinSW.exe') {
            continue
        }
        $source = Join-Path $Bundle ($relative.Replace('/', '\'))
        $targetRelative = if ($relative -eq 'WinSW.exe') { "$service.exe" } else { $relative.Replace('/', '\') }
        $target = Join-Path $Destination $targetRelative
        $parent = Split-Path -Parent $target
        if (!(Test-Path -LiteralPath $parent)) {
            New-Item -ItemType Directory -Path $parent -Force -ErrorAction Stop | Out-Null
        }
        Copy-Item -LiteralPath $source -Destination $target -Force -ErrorAction Stop
    }
}

function Write-Wrapper {
    $document = [xml]'<service><id>ZencilloLocalApi</id><name>Zencillo Local API</name><description>API local de la estación</description><executable/><arguments/><workingdirectory/><startmode>Manual</startmode><stoptimeout>20sec</stoptimeout><logpath/><log mode="roll-by-size"><sizeThreshold>10240</sizeThreshold><keepFiles>5</keepFiles></log><onfailure action="restart" delay="15 sec"/><onfailure action="restart" delay="60 sec"/><onfailure action="none"/><resetfailure>1 hour</resetfailure></service>'
    $document.SelectSingleNode('/service/executable').InnerText = $python
    $document.SelectSingleNode('/service/arguments').InnerText = "-I -m app.station_service --config ""$config"""
    $document.SelectSingleNode('/service/workingdirectory').InnerText = $binary
    $document.SelectSingleNode('/service/logpath').InnerText = $logs
    $document.Save((Join-Path $binary "$service.xml"))
}

function Test-Subnet($Address, $Cidr) {
    if ($Address -notmatch '^(\d{1,3}\.){3}\d{1,3}$' -or
        $Cidr -notmatch '^((\d{1,3}\.){3}\d{1,3})/([0-9]{1,2})$') {
        throw 'Indique IPv4 y una subred CIDR de estación.'
    }
    $network = [Net.IPAddress]::Parse($Matches[1])
    $length = [int]$Matches[3]
    $ip = [Net.IPAddress]::Parse($Address)
    $octets = $ip.GetAddressBytes()
    $minLength = if ($octets[0] -eq 10) { 8 } elseif ($octets[0] -eq 172 -and $octets[1] -ge 16 -and $octets[1] -le 31) { 12 } elseif ($octets[0] -eq 192 -and $octets[1] -eq 168) { 16 } else { 33 }
    if ($length -lt $minLength -or $length -gt 32) { throw 'La subred debe pertenecer a la LAN privada.' }
    $net = $network.GetAddressBytes()
    $remaining = $length
    for ($index = 0; $index -lt 4 -and $remaining -gt 0; $index++) {
        $bits = [Math]::Min(8,$remaining)
        $mask = 256 - [int][Math]::Pow(2,(8-$bits))
        if (($octets[$index] -band $mask) -ne ($net[$index] -band $mask)) { throw 'La IP no pertenece a la subred.' }
        $remaining -= $bits
    }
}

function Test-ApiReady($Site) {
    $uri = 'http://127.0.0.1:8765/healthz'
    $deadline = [DateTime]::UtcNow.AddSeconds(20)
    do {
        try {
            $response = Invoke-WebRequest -Uri $uri -UseBasicParsing -MaximumRedirection 0 -TimeoutSec 3
            if ($response.StatusCode -eq 200 -and ($response.Content | ConvertFrom-Json).status -eq 'ok') { return }
        } catch { }
        Start-Sleep -Milliseconds 500
    } while ([DateTime]::UtcNow -lt $deadline)
    throw 'La API no respondió por HTTP. Revise el servicio y el puerto 8765.'
}

function Import-Capturador {
    $importer = Join-Path $binary 'importer\CapturadorWindows.exe'
    if (Get-Process -Name 'CapturadorWindows' -ErrorAction SilentlyContinue) {
        throw 'Cierre Capturador antes de abrir su configuración local.'
    }
    if (!$CapturadorDatabase) { throw 'Indique la carpeta db de la instalación Capturador.' }
    $directory = (Resolve-Path -LiteralPath $CapturadorDatabase).Path
    $arguments = '"{0}" "{1}" "{2}"' -f $directory.TrimEnd('\'),$python,$data
    if ($ReplaceSql) { $arguments += ' --replace' }
    $importProcess = Start-Process -FilePath $importer -WorkingDirectory (Split-Path -Parent $importer) -ArgumentList $arguments -Wait -PassThru
    if ($importProcess.ExitCode -ne 0) { throw 'No se confirmó el perfil SQL. Revise que Capturador esté cerrado y que el usuario, la base y el certificado SQL sean válidos.' }
}

# Modo HTTP/GUI: todo vive en la carpeta del .exe (Bundle), no en Program Files.
function Use-BundleHome {
    if (!$Bundle) { $Bundle = $PSScriptRoot }
    $script:binary = (Resolve-Path -LiteralPath $Bundle).Path
    $script:data = $binary
    $script:config = Join-Path $data 'service.json'
    $script:logs = Join-Path $data 'log'
    $script:wrapper = Join-Path $binary "$service.exe"
    $script:wrapperConfig = Join-Path $binary "$service.xml"
    $script:python = Join-Path $binary 'runtime\python.exe'
}

function Use-RegisteredServiceHome {
    $imagePath = (Get-ItemProperty -LiteralPath "HKLM:\SYSTEM\CurrentControlSet\Services\$service" -Name ImagePath).ImagePath
    if ($imagePath -match '^"([^"]+)"') {
        $serviceExecutable = $Matches[1]
    } else {
        $serviceExecutable = ($imagePath -split '\s+')[0]
    }
    $serviceHome = Split-Path -Parent $serviceExecutable
    if (!(Test-Path -LiteralPath $serviceHome -PathType Container)) {
        throw 'No se encontró la carpeta real del servicio instalado.'
    }
    $script:binary = (Resolve-Path -LiteralPath $serviceHome).Path
    $script:data = $binary
    $script:config = Join-Path $data 'service.json'
    $script:logs = Join-Path $data 'log'
    $script:wrapper = Join-Path $binary "$service.exe"
    $script:wrapperConfig = Join-Path $binary "$service.xml"
    $script:python = Join-Path $binary 'runtime\python.exe'
}

function Assert-SecurityZenBesideExe {
    $securityZen = Join-Path $binary 'AUTOMATIZACION.security_zen'
    if (!(Test-Path -LiteralPath $securityZen -PathType Leaf)) {
        throw 'Coloque o sustituya AUTOMATIZACION.security_zen junto al .exe del instalador.'
    }
}

switch ($Action) {
    'SetupSimple' {
        Use-BundleHome
        if (!$WinSWHash) { $WinSWHash = (Get-Content -LiteralPath (Join-Path $binary 'WinSW.sha256') -Raw).Trim() }
        if ($registered) { throw 'La estación ya tiene Local API instalada.' }
        $null = Ensure-SqlServerOdbcDriver $binary
        if (!(Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Falta runtime\python.exe en la carpeta del instalador.' }
        $securityAvailable = Test-Path -LiteralPath (Join-Path $binary 'AUTOMATIZACION.security_zen') -PathType Leaf
        $winsw = Join-Path $binary 'WinSW.exe'
        if (!(Test-Path -LiteralPath $wrapper -PathType Leaf)) {
            if (!(Test-Path -LiteralPath $winsw -PathType Leaf)) { throw 'Falta WinSW.exe en la carpeta del instalador.' }
            if ((Get-FileHash -LiteralPath $winsw -Algorithm SHA256).Hash -ne $WinSWHash) {
                throw 'WinSW.exe no coincide con WinSW.sha256 del paquete.'
            }
            Copy-Item -LiteralPath $winsw -Destination $wrapper -Force
        }
        if (!(Test-Path -LiteralPath $logs)) { New-Item -ItemType Directory -Path $logs -ErrorAction Stop | Out-Null }
        if (!(Test-Path -LiteralPath $config)) { '{}' | Set-Content -LiteralPath $config -Encoding UTF8 }
        Write-Wrapper
        Invoke-Native $python @('-I','-m','app.initialize_station','--directory',$data)
        if ($securityAvailable) {
            Invoke-Native $python @('-I','-m','app.station_service','--config',$config,'--check')
        }
        Invoke-Native $wrapper @('install',$wrapperConfig)
        try {
            # Portable HTTP: LocalSystem evita Access Denied de la cuenta virtual sobre carpetas de lab.
            Invoke-Native sc.exe @('config',$service,'obj=','LocalSystem')
            $firewallRule = Get-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
            if ($firewallRule) {
                Set-NetFirewallRule -Name $rule -Enabled True -Profile Any
            } else {
                New-NetFirewallRule -Name $rule -DisplayName 'Zencillo Local API (HTTP)' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8765 -Profile Any | Out-Null
            }
            Invoke-Native sc.exe @('config',$service,'start=','auto')
            if ($securityAvailable) {
                Start-Service -Name $service
                (Get-Service -Name $service).WaitForStatus('Running', [TimeSpan]::FromSeconds(25))
                Test-ApiReady $null
            } else {
                'Servicio instalado y detenido. Copie AUTOMATIZACION.security_zen junto al ejecutable y pulse Iniciar.'
            }
        } catch {
            Stop-Service -Name $service -ErrorAction SilentlyContinue
            Remove-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
            & $wrapper uninstall $wrapperConfig
            throw
        }
    }
    'Setup' {
        if (!$CapturadorDatabase) { throw 'Indique la carpeta db del Capturador Windows.' }
        if (!$Bundle) { $Bundle = $PSScriptRoot }
        if (!$WinSWHash) {
            $WinSWHash = (Get-Content -LiteralPath (Join-Path $Bundle 'WinSW.sha256') -Raw).Trim()
        }
        if ($registered) { throw 'La estación ya tiene un servicio Local API. Use Verificar o el procedimiento de actualización.' }
        if (Test-Path -LiteralPath $config) {
            $saved = Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
            $targetName = if ($DnsName) { $DnsName } else { $Listen }
            if ($saved.station -ne $Station -or $saved.listen -ne $Listen -or
                $saved.dnsName -ne $targetName -or $saved.port -ne $Port -or $saved.subnet -ne $LanSubnet) {
                throw 'El perfil preparado corresponde a otra estación o dirección. Revise la configuración antes de continuar.'
            }
            if (Test-Path -LiteralPath (Join-Path $data 'sql.dpapi') -PathType Leaf) {
                if (!$ReplaceSql) { $CapturadorDatabase = '' }
            }
        } else {
            & $PSCommandPath -Action Prepare -Bundle $Bundle -WinSWHash $WinSWHash -Station $Station -Listen $Listen `
                -DnsName $DnsName -Port $Port -LanSubnet $LanSubnet -Certificate $Certificate `
                -PrivateKey $PrivateKey -DevicesFile $DevicesFile -SecurityZenFile $SecurityZenFile `
                -AcceptOdbcLicense:$AcceptOdbcLicense -Apply -Confirm:$false
        }
        & $PSCommandPath -Action Install -CapturadorDatabase $CapturadorDatabase -ReplaceSql:$ReplaceSql -Apply -Confirm:$false
    }
    'Import' { Import-Capturador }
    'Receive' {
        if ($ConfirmStation -notmatch '^[1-9][0-9]*/[1-9][0-9]*/[1-9][0-9]*$') {
            throw 'Confirme compañía/centro/isla del Capturador autorizado.'
        }
        $site = Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
        Test-Subnet $ImportSourceIp $site.subnet
        if ($ImportPort -eq $site.port) { throw 'El puerto temporal debe ser distinto del operativo.' }
        $temporaryRule = "$service-Import-$([Guid]::NewGuid().ToString('N'))"
        New-NetFirewallRule -Name $temporaryRule -DisplayName 'Zencillo Local API (importación temporal)' -Direction Inbound -Action Allow -Protocol TCP -LocalAddress $site.listen -LocalPort $ImportPort -RemoteAddress $ImportSourceIp -Profile Any | Out-Null
        try {
            $options = @('-I','-m','app.import_station_lan','--directory',$data,'--port',"$ImportPort",'--source',$ImportSourceIp,'--confirm-station',$ConfirmStation)
            if ($ReplaceSql) { $options += '--replace' }
            Invoke-Native $python $options
        } finally {
            Remove-NetFirewallRule -Name $temporaryRule -ErrorAction SilentlyContinue
        }
    }
    'Prepare' {
        if ($registered -or (Test-Path -LiteralPath $config)) { throw 'La estación ya está preparada. Use las opciones de mantenimiento.' }
        if (!$Station -or !$Certificate -or !$PrivateKey -or !$DevicesFile -or !$SecurityZenFile) { throw 'Faltan datos de estación, TLS, registro de dispositivos o archivo de conexión.' }
        Test-Subnet $Listen $LanSubnet
        if (!$DnsName) { $DnsName = $Listen }
        if ($DnsName -notmatch '^[a-zA-Z0-9][a-zA-Z0-9.-]{0,252}$') { throw 'Nombre HTTPS no válido.' }
        $devices = Get-Content -LiteralPath $DevicesFile -Raw | ConvertFrom-Json
        if (!(Get-SqlServerOdbcDriver)) {
            if (!$AcceptOdbcLicense) { throw 'Confirme la licencia de Microsoft antes de instalar ODBC Driver 18.' }
            $odbc = Join-Path $Bundle 'msodbcsql.msi'
            $signature = Get-AuthenticodeSignature -LiteralPath $odbc
            if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch '(?:^|,\s*)O=Microsoft Corporation(?:,|$)') {
                throw 'El instalador ODBC incluido requiere firma válida de Microsoft.'
            }
            $odbcProcess = Start-Process -FilePath msiexec.exe -ArgumentList "/i ""$odbc"" /qn /norestart IACCEPTMSODBCSQLLICENSETERMS=YES" -Wait -PassThru -WindowStyle Hidden
            if ($odbcProcess.ExitCode -eq 3010) { throw 'Reinicie Windows para completar la instalación de ODBC.' }
            if ($odbcProcess.ExitCode -ne 0) { throw "Falló la instalación de ODBC ($($odbcProcess.ExitCode))." }
        }
        if (Test-Path -LiteralPath $binary) { throw 'Ya existe el directorio de programa. Verifique la preparación anterior.' }
        New-Item -ItemType Directory -Path $binary -ErrorAction Stop | Out-Null
        Protect-Folder $binary ''
        Stage-Files $binary
        New-Item -ItemType Directory -Path $data -ErrorAction Stop | Out-Null
        Protect-Folder $data ''
        New-Item -ItemType Directory -Path $logs -ErrorAction Stop | Out-Null
        Copy-Item -LiteralPath $Certificate -Destination (Join-Path $data 'server-chain.pem')
        Copy-Item -LiteralPath $PrivateKey -Destination (Join-Path $data 'server-key.pem')
        $securityZen = Get-Item -LiteralPath $SecurityZenFile -Force
        if ($securityZen.PSIsContainer -or ($securityZen.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw 'El archivo de conexión seleccionado no es válido.'
        }
        Copy-Item -LiteralPath $securityZen.FullName -Destination (Join-Path $data 'AUTOMATIZACION.security_zen')
        [ordered]@{station=$Station;listen=$Listen;port=$Port;subnet=$LanSubnet;dnsName=$DnsName;devices=$devices} |
            ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $config -Encoding UTF8
        Write-Wrapper
        Invoke-Native $python @('-I','-m','app.initialize_station','--directory',$data)
    }
    'Install' {
        if ($registered) { throw 'El servicio de esta estación ya existe.' }
        if ($CapturadorDatabase) { Import-Capturador }
        Invoke-Native $python @('-I','-m','app.station_service','--config',$config,'--check')
        $site = Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
        Test-Subnet $site.listen $site.subnet
        Invoke-Native $wrapper @('install',$wrapperConfig)
        try {
            Invoke-Native sc.exe @('config',$service,'obj=', $principal)
            Invoke-Native sc.exe @('sidtype',$service,'unrestricted')
            Protect-Folder $binary 'ReadAndExecute'
            Protect-Folder $data 'ReadAndExecute'
            Protect-Folder $logs 'Modify'
            New-NetFirewallRule -Name $rule -DisplayName 'Zencillo Local API (LAN)' -Direction Inbound -Action Allow -Protocol TCP -LocalAddress $site.listen -LocalPort $site.port -RemoteAddress $site.subnet -Profile Any | Out-Null
            Invoke-Native sc.exe @('config',$service,'start=','auto')
            Start-Service -Name $service
            (Get-Service -Name $service).WaitForStatus('Running', [TimeSpan]::FromSeconds(25))
            Test-ApiReady $site
        } catch {
            Stop-Service -Name $service -ErrorAction SilentlyContinue
            Remove-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
            & $wrapper uninstall $wrapperConfig
            throw
        }
    }
    'Update' {
        if (!$registered) { throw 'Servicio no instalado.' }
        Use-RegisteredServiceHome
        if (!$WinSWHash) { $WinSWHash = (Get-Content -LiteralPath (Join-Path $Bundle 'WinSW.sha256') -Raw).Trim() }
        $securityAvailable = Test-Path -LiteralPath (Join-Path $binary 'AUTOMATIZACION.security_zen') -PathType Leaf
        $wasRunning = $registered.Status -eq 'Running'
        $release = Join-Path $env:ProgramData ("ZencilloLocalApi\updates\" + [Guid]::NewGuid().ToString("N"))
        $staged = Join-Path $release 'staged'
        $backup = Join-Path $release 'previous'
        New-Item -ItemType Directory -Path $release -Force | Out-Null
        New-Item -ItemType Directory -Path $staged,$backup -ErrorAction Stop | Out-Null
        Stage-Files $staged
        if ($securityAvailable) {
            Invoke-Native (Join-Path $staged 'runtime\python.exe') @('-I','-m','app.station_service','--config',$config,'--check')
        }
        Stop-Service -Name $service -ErrorAction SilentlyContinue
        (Get-Service -Name $service).WaitForStatus('Stopped',[TimeSpan]::FromSeconds(25))
        $moved = @()
        $activated = @()
        try {
            foreach ($part in @('runtime',"$service.exe")) {
                Move-Item -LiteralPath (Join-Path $binary $part) -Destination $backup
                $moved += $part
                Move-Item -LiteralPath (Join-Path $staged $part) -Destination $binary
                $activated += $part
            }
            $firewallRule = Get-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
            if ($firewallRule) {
                Set-NetFirewallRule -Name $rule -Enabled True -Profile Any
            } else {
                New-NetFirewallRule -Name $rule -DisplayName 'Zencillo Local API (HTTP)' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8765 -Profile Any | Out-Null
            }
            if ($securityAvailable) {
                Start-Service -Name $service
                (Get-Service -Name $service).WaitForStatus('Running',[TimeSpan]::FromSeconds(25))
                Test-ApiReady (Get-Content -LiteralPath $config -Raw | ConvertFrom-Json)
            }
        } catch {
            Stop-Service -Name $service -ErrorAction SilentlyContinue
            foreach ($part in $activated) { Move-Item -LiteralPath (Join-Path $binary $part) -Destination $staged }
            foreach ($part in $moved) { Move-Item -LiteralPath (Join-Path $backup $part) -Destination $binary }
            if ($wasRunning -and $securityAvailable) { Start-Service -Name $service }
            throw
        }
        if ($securityAvailable) {
            'Actualización aplicada. Se retiene previous para rollback y revisión del técnico.'
        } else {
            'Actualización aplicada; servicio detenido hasta copiar AUTOMATIZACION.security_zen y pulsar Iniciar.'
        }
    }
    'Uninstall' {
        if ($registered) { Use-RegisteredServiceHome }
        if ($registered) {
            Stop-Service -Name $service -ErrorAction SilentlyContinue
            $currentService = Get-Service -Name $service -ErrorAction SilentlyContinue
            if ($currentService -and $currentService.Status -ne 'Stopped') {
                $currentService.WaitForStatus('Stopped',[TimeSpan]::FromSeconds(25))
            }
            if (Test-Path -LiteralPath $wrapper -PathType Leaf) {
                Invoke-Native $wrapper @('uninstall',$wrapperConfig)
            } else {
                # Permite recuperar instalaciones cuyo paquete fue movido o eliminado.
                Invoke-Native sc.exe @('delete',$service)
            }
            Remove-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
        }
        'Configuración y credenciales conservadas en la carpeta del instalador.'
    }
    'Start' {
        if ($registered) { Use-RegisteredServiceHome }
        Assert-SecurityZenBesideExe
        Invoke-Native sc.exe @('config',$service,'start=','auto')
        Start-Service -Name $service
        Test-ApiReady $null
    }
    'Stop' {
        if ($registered) { Use-RegisteredServiceHome }
        Stop-Service -Name $service
    }
}
