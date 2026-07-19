$ErrorActionPreference = "Continue"
$Root = Split-Path $PSScriptRoot -Parent
$State = Join-Path $Root ".pilot-portable"
$PidFile = Join-Path $State "processes.json"
$Tailscale = Join-Path $env:ProgramFiles "Tailscale\tailscale.exe"

if (Test-Path $PidFile) {
    $pids = Get-Content -Raw $PidFile | ConvertFrom-Json
    @($pids.backend, $pids.frontend) | ForEach-Object {
        if ($_ -and (Get-Process -Id $_ -ErrorAction SilentlyContinue)) {
            Stop-Process -Id $_ -Force
        }
    }
    Remove-Item $PidFile -Force
}
if (Test-Path $Tailscale) { & $Tailscale serve reset | Out-Null }
Write-Host "Piloto SGG detenido correctamente." -ForegroundColor Green
