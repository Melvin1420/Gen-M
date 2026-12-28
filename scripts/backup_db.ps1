# Back up the Gen-M database to a timestamped .sql file.
param(
    [string]$Database = "gen_m",
    [string]$User = "root",
    [string]$MySqlBin = "C:\Program Files\MySQL\MySQL Server 8.0\bin"
)

$ErrorActionPreference = "Stop"

$mysqldump = Join-Path $MySqlBin "mysqldump.exe"
if (-not (Test-Path $mysqldump)) { throw "mysqldump not found at $mysqldump" }

$backupDir = Join-Path (Split-Path $PSScriptRoot -Parent) "backups"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null

$stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$file = Join-Path $backupDir "${Database}_$stamp.sql"

# --result-file avoids PowerShell changing the file's encoding.
# --single-transaction gives a consistent snapshot of InnoDB tables.
& $mysqldump --user=$User --password --single-transaction --routines --triggers --result-file=$file $Database

if ($LASTEXITCODE -ne 0) {
    Remove-Item $file -ErrorAction SilentlyContinue
    throw "Backup failed (mysqldump exit code $LASTEXITCODE)"
}

Write-Host "Backup saved: $file"
