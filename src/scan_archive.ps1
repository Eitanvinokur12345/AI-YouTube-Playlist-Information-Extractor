$ErrorActionPreference = 'Stop'
$folder = (Resolve-Path 'scratch/archive-screen').Path
$report = Get-Content -Raw -Encoding utf8 scratch/screen.json | ConvertFrom-Json
function Test-ArchiveBytes {
    $files = Get-ChildItem -LiteralPath $folder -File
    if ($files.Count -ne @($report.shards.PSObject.Properties).Count) { throw 'Shard count mismatch' }
    foreach ($file in $files) {
        if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne $report.shards.($file.Name)) { throw 'Shard changed' }
    }
}
Test-ArchiveBytes
$scanner = Get-ChildItem 'C:/ProgramData/Microsoft/Windows Defender/Platform/*/MpCmdRun.exe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$startUtc = [DateTime]::UtcNow.ToString('o')
$log = & $scanner.FullName -Scan -ScanType 3 -File $folder -DisableRemediation
$code = $LASTEXITCODE
$log | Set-Content -Encoding utf8 scratch/archive-defender.txt
$log
if ($code -ne 0 -or ($log -join ' ') -notmatch 'found no threats') { throw 'Review scan result' }
Test-ArchiveBytes
@{start_utc=$startUtc;end_utc=[DateTime]::UtcNow.ToString('o');exit_code=$code;scanner=$scanner.VersionInfo.FileVersion;signature=(Get-MpComputerStatus).AntivirusSignatureVersion;result='no_detection';report_sha256=(Get-FileHash scratch/screen.json).Hash.ToLower()} | ConvertTo-Json | Set-Content -Encoding utf8 scratch/archive-receipt.json
