$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
$PilotState = Join-Path $Root ".pilot-portable"
$Python = Join-Path $Root "backend\venv\Scripts\python.exe"
$PackageJson = Join-Path $Root "frontend-react\package.json"

Write-Host "SGG 27.9 - Preparando piloto portatil" -ForegroundColor Cyan
if (-not (Test-Path $Python)) { throw "No se encontró backend\venv. Instala primero la base local de SGG." }
if (-not (Test-Path $PackageJson)) { throw "No se encontró frontend-react\package.json." }
if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) { throw "Node.js/npm no está disponible." }

New-Item -ItemType Directory -Force -Path $PilotState | Out-Null
$SecretFile = Join-Path $PilotState "secret.txt"
if (-not (Test-Path $SecretFile)) {
    $bytes = New-Object byte[] 48
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    (-join ($bytes | ForEach-Object { $_.ToString("x2") })) | Set-Content -NoNewline -Encoding ASCII $SecretFile
    & icacls.exe $SecretFile /inheritance:r /grant:r "${env:USERNAME}:(R,W)" | Out-Null
}

Push-Location (Join-Path $Root "frontend-react")
try {
    if (-not (Test-Path "node_modules")) { & npm.cmd install }
    & npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw "Falló la compilación del frontend." }
} finally { Pop-Location }

$Tailscale = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"
if (-not (Test-Path $Tailscale)) {
    Write-Host "Falta Tailscale. Instálalo en el PC y en el teléfono antes de iniciar." -ForegroundColor Yellow
} else {
    Write-Host "Tailscale detectado." -ForegroundColor Green
}

Write-Host "Preparación completada." -ForegroundColor Green
Write-Host "Siguiente paso: doble clic en INICIAR_PILOTO.bat"
Write-Host "El computador debe permanecer encendido y sin suspensión durante la prueba."
