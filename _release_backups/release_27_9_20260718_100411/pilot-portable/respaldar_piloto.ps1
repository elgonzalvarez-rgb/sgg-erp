$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
$EnvFile = Join-Path $Root "backend\.env"
$BackupDir = Join-Path $Root "_PILOT_BACKUPS"

$config = @{}
if (Test-Path $EnvFile) {
    Get-Content $EnvFile | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') { $config[$matches[1].Trim()] = $matches[2].Trim().Trim('"') }
    }
}
$DbHost = if ($config.DB_HOST) { $config.DB_HOST } else { "localhost" }
$DbPort = if ($config.DB_PORT) { $config.DB_PORT } else { "5432" }
$DbName = if ($config.DB_NAME) { $config.DB_NAME } else { "sgg" }
$DbUser = if ($config.DB_USER) { $config.DB_USER } else { "postgres" }
$env:PGPASSWORD = $config.DB_PASSWORD

$PgDump = Get-ChildItem "$env:ProgramFiles\PostgreSQL\*\bin\pg_dump.exe" -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1
if (-not $PgDump) { throw "No se encontró pg_dump de PostgreSQL." }

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$Output = Join-Path $BackupDir "sgg_piloto_$Stamp.dump"
& $PgDump.FullName -h $DbHost -p $DbPort -U $DbUser -d $DbName -Fc -f $Output
if ($LASTEXITCODE -ne 0) { throw "Falló el respaldo de PostgreSQL." }
Get-ChildItem $BackupDir -Filter "sgg_piloto_*.dump" | Where-Object LastWriteTime -lt (Get-Date).AddDays(-14) | Remove-Item
$env:PGPASSWORD = $null
Write-Host "Respaldo creado: $Output" -ForegroundColor Green
