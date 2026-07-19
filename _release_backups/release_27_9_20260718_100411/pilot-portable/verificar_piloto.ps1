$ErrorActionPreference = "Continue"
$Root = Split-Path $PSScriptRoot -Parent
$Tailscale = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"

try {
    $health = Invoke-RestMethod "http://127.0.0.1:8000/health" -TimeoutSec 5
    if ($health.status -eq "healthy") { Write-Host "[OK] API y PostgreSQL" -ForegroundColor Green }
    else { Write-Host "[ERROR] Salud de SGG" -ForegroundColor Red }
} catch { Write-Host "[ERROR] SGG no responde" -ForegroundColor Red }

try {
    $page = Invoke-WebRequest "http://127.0.0.1:4173" -UseBasicParsing -TimeoutSec 5
    if ($page.StatusCode -eq 200) { Write-Host "[OK] Aplicación web/móvil" -ForegroundColor Green }
} catch { Write-Host "[ERROR] Frontend no responde" -ForegroundColor Red }

if (Test-Path $Tailscale) {
    Write-Host "Estado del acceso privado:"
    & $Tailscale serve status
} else { Write-Host "[ERROR] Tailscale no instalado" -ForegroundColor Red }
