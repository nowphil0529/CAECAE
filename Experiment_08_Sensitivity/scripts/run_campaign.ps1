# Experiment 08 campaign (runs after Experiment 07). Uses the Experiment 03 scripts.
# Part 1: H30_t1_N24 and H30_t3_N24 - fills the two estimated temperatures of the final design table
#         (same 40 W, 25 degC conditions as Experiment 04).
# Part 2: sensitivity of the recommended design H30_t2_N24: 50 W at 25 degC, and 40 W at 40 degC ambient.
#         Same mesh as the Experiment 04 H30_t2_N24 case, copied into a new case folder.
# Each case: no radiation, then emissivity 0.1 restart. Finished cases are skipped.
$work = Join-Path $env:USERPROFILE 'ansys-work'
$py = "$work\.venv\Scripts\python.exe"
Set-Location (Join-Path $PSScriptRoot '..\..\Experiment_03_Baseline_Housing\scripts')
$run = "$work\exp03_run"
$cases = "$run\cases"
$log = "$run\exp08_campaign_log.txt"
# tag, H, t, N, Q [W], ambient [degC]
$runs = @(
    @('H30_t1_N24', 30, 1, 24, 40, 25),
    @('H30_t3_N24', 30, 3, 24, 40, 25),
    @('H30_t2_N24_q50', 30, 2, 24, 50, 25),
    @('H30_t2_N24_amb40', 30, 2, 24, 40, 40)
)
function Write-Log($msg) { "$(Get-Date -Format s) $msg" | Out-File -Append $log }

foreach ($c in $runs) {
    $tag, $H, $t, $N, $q, $amb = $c
    $dir = "$cases\$tag"
    if (-not (Test-Path "$dir\mesh.msh")) {
        $base = "H$($H)_t$($t)_N$($N)"
        if ($tag -ne $base -and (Test-Path "$cases\$base\mesh.msh")) {
            New-Item -ItemType Directory -Force $dir | Out-Null
            Copy-Item "$cases\$base\mesh.msh" "$dir\mesh.msh"
            Write-Log "MESH $tag copied from $base"
        } else {
            & $py make_housing_mesh.py $H $t $N | Out-File -Append $log
        }
    }
    if (Test-Path "$dir\results.csv") { Write-Log "SKIP $tag no radiation (done)" }
    else {
        Write-Log "START $tag no radiation ($q W, $amb C)"
        & $py -u run_housing.py $tag $q $amb *> "$run\${tag}_log.txt"
        Select-String -Path "$run\${tag}_log.txt" -Pattern '^\{|Traceback|Error' |
            ForEach-Object { $_.Line } | Out-File -Append $log
        Write-Log "END $tag no radiation"
    }
    if (Test-Path "$dir\results_eps0.1.csv") { Write-Log "SKIP $tag eps 0.1 (done)"; continue }
    if (-not (Test-Path "$dir\$tag.dat.h5")) { Write-Log "MISSING $tag data - eps 0.1 skipped"; continue }
    Write-Log "START $tag eps 0.1"
    & $py -u run_housing_rad.py $tag 0.1 $q $amb *> "$run\${tag}_eps0.1_log.txt"
    Select-String -Path "$run\${tag}_eps0.1_log.txt" -Pattern '^\{|Traceback|Error' |
        ForEach-Object { $_.Line } | Out-File -Append $log
    Write-Log "END $tag eps 0.1"
}
Write-Log "CAMPAIGN DONE"
