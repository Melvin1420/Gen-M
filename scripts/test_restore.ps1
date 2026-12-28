# Restore the newest backup into a throwaway database and compare row counts.
param(
    [string]$Database = "gen_m",
    [string]$User = "root",
    [string]$MySqlBin = "C:\Program Files\MySQL\MySQL Server 8.0\bin"
)

$ErrorActionPreference = "Stop"
$target = "${Database}_restore_test"   # never the live database
$mysql = Join-Path $MySqlBin "mysql.exe"

$backupDir = Join-Path (Split-Path $PSScriptRoot -Parent) "backups"
$backup = Get-ChildItem $backupDir -Filter "${Database}_*.sql" |
    Sort-Object Name -Descending | Select-Object -First 1
if (-not $backup) { throw "No backup found in $backupDir" }

function Invoke-Sql([string]$Sql, [string]$Db = "") {
    $opts = @("--user=$User", "--batch", "--skip-column-names", "--execute=$Sql")
    if ($Db) { $opts += $Db }
    $result = & $mysql @opts
    if ($LASTEXITCODE -ne 0) { throw "mysql failed running: $Sql" }
    return $result
}

# Ask once; the password is cleared again in 'finally'.
$secure = Read-Host "MySQL password for $User" -AsSecureString
$env:MYSQL_PWD = (New-Object PSCredential($User, $secure)).GetNetworkCredential().Password

try {
    Invoke-Sql "DROP DATABASE IF EXISTS $target; CREATE DATABASE $target;"
    Invoke-Sql ("source " + $backup.FullName.Replace("\", "/")) $target

    $failed = $false
    foreach ($table in Invoke-Sql "SHOW TABLES" $Database) {
        $live = Invoke-Sql "SELECT COUNT(*) FROM ``$table``" $Database
        $restored = Invoke-Sql "SELECT COUNT(*) FROM ``$table``" $target
        Write-Host "$table : live=$live restored=$restored"
        if ($live -ne $restored) { $failed = $true }
    }

    if ($failed) { throw "Row counts differ." }
    Write-Host "Restore test passed using $($backup.Name)"
}
finally {
    Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
}
