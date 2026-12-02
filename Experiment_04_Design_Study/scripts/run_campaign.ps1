# Experiment 04 campaign: 11 housing designs = H {10,20,30} x N {8,16,24} at t = 2 mm
# plus t = 1 and 3 mm at H = 20, N = 16. Uses the Experiment 03 scripts unchanged.
# Pass 1: no radiation (all designs). Pass 2: radiation, emissivity 0.1 (restart from pass 1).
# Cases whose result file already exists are skipped (the baseline H20_t2_N16 was run in Exp 03).
$work = Join-Path $env:USERPROFILE 'ansys-work'          # ASCII-only venv + Fluent run folder
$py = "$work\.venv\Scripts\python.exe"
Set-Location (Join-Path $PSScriptRoot '..\..\Experiment_03_Baseline_Housing\scripts')
$run = "$work\exp03_run"
$cases = "$run\cases"
$log = "$run\exp04_campaign_log.txt"
$designs = @(
    @(20, 2, 16), @(10, 2, 16), @(30, 2, 16), @(20, 2, 8), @(20, 2, 24),
    @(20, 1, 16), @(20, 3, 16), @(10, 2, 8), @(10, 2, 24), @(30, 2, 8), @(30, 2, 24)
)
function Write-Log($msg) { "$(Get-Date -Format s) $msg" | Out-File -Append $log }

foreach ($d in $designs) {
    $tag = "H$($d[0])_t$($d[1])_N$($d[2])"
    if (Test-Path "$cases\$tag\results.csv") { Write-Log "SKIP $tag (no radiation, done)"; continue }
    if (-not (Test-Path "$cases\$tag\mesh.msh")) {
        & $py make_housing_mesh.py $d[0] $d[1] $d[2] | Out-File -Append $log
    }
    Write-Log "START $tag no radiation"
    & $py -u run_housing.py $tag *> "$run\${tag}_log.txt"
    Select-String -Path "$run\${tag}_log.txt" -Pattern '^\{|Traceback|Error' |
        ForEach-Object { $_.Line } | Out-File -Append $log
    Write-Log "END $tag no radiation"
}
foreach ($d in $designs) {
    $tag = "H$($d[0])_t$($d[1])_N$($d[2])"
    if (Test-Path "$cases\$tag\results_eps0.1.csv") { Write-Log "SKIP $tag eps 0.1 (done)"; continue }
    if (-not (Test-Path "$cases\$tag\$tag.dat.h5")) { Write-Log "MISSING $tag data - eps 0.1 skipped"; continue }
    Write-Log "START $tag eps 0.1"
    & $py -u run_housing_rad.py $tag 0.1 *> "$run\${tag}_eps0.1_log.txt"
    Select-String -Path "$run\${tag}_eps0.1_log.txt" -Pattern '^\{|Traceback|Error' |
        ForEach-Object { $_.Line } | Out-File -Append $log
    Write-Log "END $tag eps 0.1"
}
Write-Log "CAMPAIGN DONE"
