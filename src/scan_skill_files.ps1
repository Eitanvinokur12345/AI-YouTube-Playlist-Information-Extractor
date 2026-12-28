$ErrorActionPreference = 'Stop'
$directory = (Resolve-Path 'scratch/skillscan').Path
$catalog = Get-Content -Raw -Encoding utf8 data/research_skills.json | ConvertFrom-Json
$expected = @($catalog.artifacts.sha256 | Sort-Object -Unique)
function Test-SkillBytes {
    $found = @(Get-ChildItem -LiteralPath $directory -File | Get-FileHash | ForEach-Object { $_.Hash.ToLower() } | Sort-Object)
    if (Compare-Object $expected $found) { throw 'Skill hash mismatch' }
}
Test-SkillBytes
$scanner = Get-ChildItem 'C:/ProgramData/Microsoft/Windows Defender/Platform/*/MpCmdRun.exe' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$started = [DateTime]::UtcNow.ToString('o')
$log = & $scanner.FullName -Scan -ScanType 3 -File $directory -DisableRemediation
$code = $LASTEXITCODE
$log
if ($code -ne 0 -or ($log -join ' ') -notmatch 'found no threats') { throw 'Review scan result' }
Test-SkillBytes
@{start_utc=$started;end_utc=[DateTime]::UtcNow.ToString('o');exit_code=$code;scanner=$scanner.VersionInfo.FileVersion;signature=(Get-MpComputerStatus).AntivirusSignatureVersion;result='no_detection';source_artifact_hashes=$expected;scope='SKILL.md bytes only. No dependency or runtime trust.'} | ConvertTo-Json | Set-Content -Encoding utf8 data/research_skill_scan.json
