$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
$State = Join-Path $Root ".pilot-portable"
$SecretFile = Join-Path $State "secret.txt"
$Python = Join-Path $Root "backend\venv\Scripts\python.exe"
$Tailscale = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"
$PidFile = Join-Path $State "processes.json"
$Logs = Join-Path $State "logs"

if (-not (Test-Path $SecretFile)) { throw "Ejecuta primero INSTALAR_PILOTO.bat." }
if (-not (Test-Path $Tailscale)) { throw "Instala Tailscale en Windows e inicia sesión." }
New-Item -ItemType Directory -Force -Path $Logs | Out-Null

$status = & $Tailscale status 2>&1
if ($LASTEXITCODE -ne 0) { throw "Tailscale no está conectado. Ábrelo e inicia sesión." }

$env:ENVIRONMENT = "production"
$env:DEBUG = "false"
$env:SECRET_KEY = (Get-Content -Raw $SecretFile).Trim()
$env:ACCESS_TOKEN_EXPIRE_MINUTES = "120"
$env:CORS_ORIGINS = "http://127.0.0.1:4173"

$Backend = Start-Process -FilePath $Python `
    -ArgumentList @("-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000", "--workers", "1") `
    -WorkingDirectory (Join-Path $Root "backend") -WindowStyle Minimized -PassThru `
    -RedirectStandardOutput (Join-Path $Logs "backend.out.log") `
    -RedirectStandardError (Join-Path $Logs "backend.err.log")

$Frontend = Start-Process -FilePath "npm.cmd" `
    -ArgumentList @("run", "preview", "--", "--host", "127.0.0.1", "--port", "4173") `
    -WorkingDirectory (Join-Path $Root "frontend-react") -WindowStyle Minimized -PassThru `
    -RedirectStandardOutput (Join-Path $Logs "frontend.out.log") `
    -RedirectStandardError (Join-Path $Logs "frontend.err.log")

@{ backend = $Backend.Id; frontend = $Frontend.Id } | ConvertTo-Json | Set-Content $PidFile

$ready = $false
1..30 | ForEach-Object {
    if (-not $ready) {
        try {
            $health = Invoke-RestMethod "http://127.0.0.1:8000/health" -TimeoutSec 3
            $page = Invoke-WebRequest "http://127.0.0.1:4173" -UseBasicParsing -TimeoutSec 3
            $ready = ($health.status -eq "healthy" -and $page.StatusCode -eq 200)
        } catch { Start-Sleep -Seconds 2 }
    }
}
if (-not $ready) { throw "SGG no respondió. Revisa .pilot-portable\logs." }

& $Tailscale serve --bg http://127.0.0.1:4173
if ($LASTEXITCODE -ne 0) { throw "No fue posible activar el acceso HTTPS privado." }

Write-Host "SGG está operativo en el PC y la red privada." -ForegroundColor Green
& $Tailscale serve status
Write-Host "Abre la dirección HTTPS mostrada arriba desde el teléfono."
