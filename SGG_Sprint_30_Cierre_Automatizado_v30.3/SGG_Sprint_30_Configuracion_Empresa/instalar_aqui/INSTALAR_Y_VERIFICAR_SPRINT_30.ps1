param(
    [string]$SggRoot = ""
)

$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"
$PackageRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

function Write-Step($message) {
    Write-Host ""
    Write-Host "==> $message" -ForegroundColor Cyan
}

function Test-SggRoot {
    param([string]$Path)

    if (-not $Path) { return $false }

    try {
        $resolved = (Resolve-Path $Path -ErrorAction Stop).Path
    }
    catch {
        return $false
    }

    # Nunca aceptar la carpeta del instalador ni ninguna subcarpeta del paquete.
    $packageResolved = (Resolve-Path $PackageRoot).Path
    if ($resolved.StartsWith($packageResolved, [System.StringComparison]::OrdinalIgnoreCase)) {
        return $false
    }

    return (
        (Test-Path (Join-Path $resolved "backend")) -and
        (Test-Path (Join-Path $resolved "frontend-react"))
    )
}

function Resolve-SggRoot {
    param([string]$Candidate)

    $candidates = @()

    if ($Candidate) {
        $candidates += $Candidate
    }

    # Ruta oficial del proyecto del usuario.
    $candidates += "C:\Users\$env:USERNAME\Desktop\SGG"

    # También permitir ejecutar desde la raíz real del proyecto.
    $candidates += (Get-Location).Path

    foreach ($path in $candidates | Select-Object -Unique) {
        if (Test-SggRoot $path) {
            return (Resolve-Path $path).Path
        }
    }

    throw @"
No se encontró la raíz real de SGG.

La carpeta debe contener:
  backend
  frontend-react

Ejecuta así:
  INSTALAR_Y_VERIFICAR_SPRINT_30.bat "C:\Users\$env:USERNAME\Desktop\SGG"
"@
}

$Root = Resolve-SggRoot -Candidate $SggRoot
Write-Host "SGG real detectado en: $Root" -ForegroundColor Green

$InstallScript = Join-Path $PackageRoot "scripts\instalar_sprint_30.py"
$VerifyScript = Join-Path $PackageRoot "verificar_aqui\verificar_sprint_30.py"
$Migration = Join-Path $PackageRoot "instalar_aqui\backend\migrations_sprint_30.sql"
$VersionFile = Join-Path $Root ".sgg_release.json"

Write-Step "Validando Python"
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    throw "Python no está disponible en PATH."
}

Write-Step "Instalando archivos del Sprint 30 en la raíz real"
& python $InstallScript $Root
if ($LASTEXITCODE -ne 0) {
    throw "La instalación de archivos falló."
}

Write-Step "Buscando configuración PostgreSQL"
$EnvFile = Join-Path $Root "backend\.env"
$Psql = Get-Command psql -ErrorAction SilentlyContinue

if ((Test-Path $EnvFile) -and $Psql) {
    $envMap = @{}
    Get-Content $EnvFile | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $envMap[$matches[1].Trim()] = $matches[2].Trim().Trim('"').Trim("'")
        }
    }

    $dbHost = if ($envMap["DB_HOST"]) { $envMap["DB_HOST"] } else { "localhost" }
    $dbPort = if ($envMap["DB_PORT"]) { $envMap["DB_PORT"] } else { "5432" }
    $dbName = $envMap["DB_NAME"]
    $dbUser = $envMap["DB_USER"]
    $dbPass = $envMap["DB_PASSWORD"]

    if ($dbName -and $dbUser) {
        Write-Step "Aplicando migración PostgreSQL"
        if ($dbPass) { $env:PGPASSWORD = $dbPass }
        & psql -h $dbHost -p $dbPort -U $dbUser -d $dbName -v ON_ERROR_STOP=1 -f $Migration
        if ($LASTEXITCODE -ne 0) {
            throw "La migración PostgreSQL falló. Usa rollback antes de continuar."
        }
    }
    else {
        Write-Host "No se encontraron DB_NAME y DB_USER. La migración debe aplicarse manualmente." -ForegroundColor Yellow
    }
}
else {
    Write-Host "psql no está en PATH o no existe backend\.env. La migración debe aplicarse manualmente desde pgAdmin." -ForegroundColor Yellow
}

Write-Step "Verificando Sprint 30"
& python $VerifyScript $Root
if ($LASTEXITCODE -ne 0) {
    throw "La verificación del Sprint 30 falló."
}

Write-Step "Registrando versión activa"
$release = @{
    product = "SGG ERP"
    release = "30.0"
    sprint = 30
    status = "installed"
    installed_at = (Get-Date).ToString("s")
    delivery_pattern = @("instalar_aqui", "verificar_aqui", "rollback")
}
$release | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $VersionFile

Write-Host ""
Write-Host "=====================================================" -ForegroundColor Green
Write-Host " SPRINT 30 INSTALADO Y VERIFICADO" -ForegroundColor Green
Write-Host " Base activa registrada en .sgg_release.json" -ForegroundColor Green
Write-Host "=====================================================" -ForegroundColor Green
