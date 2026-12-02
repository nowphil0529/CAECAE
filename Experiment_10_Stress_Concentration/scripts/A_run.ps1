# Experiment 10 laptop A: static thermal stress of the H30_t2_N24 cyclic sector without fillet.
#   powershell -File A_run.ps1 -Run P1 -Cases P1_0.625,P1_1.25
#   powershell -File A_run.ps1 -Run P2 -Cases P2_0.625,P2_0.3125,P2_0.156 -SphereR 3
# Copied from Experiment_09 run_p8.ps1 (paths changed). TEMP/TMP are moved to an ASCII folder only when the
# user name is not ASCII (docs/03_troubleshooting.md 1-1).
param([string]$Run = "P1", [string]$Cases = "P1_0.625,P1_1.25", [string]$Images = "1",
      [string]$SphereR = "3", [string]$Method = "multizone",
      [string]$Bias = "", [string]$MeshOnly = "0")
$root = if ($env:FIN_CAE_ROOT) { $env:FIN_CAE_ROOT } else { Join-Path ([Environment]::GetFolderPath("Desktop")) "fin-housing-cae" }
$env:FIN_CAE_ROOT = $root
if ($env:USERNAME -match '[^\x00-\x7F]') {
    New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null
    $env:TEMP = "C:\cfdwork\tmp"; $env:TMP = "C:\cfdwork\tmp"
}
$base = "$root\Experiment_10_Stress_Concentration"
$geo = "$root\Experiment_09_Workbench_Cyclic\geometry\sector_H30_t2_N24.stp"
$wb = "C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe"
New-Item -ItemType Directory -Force "$base\logs", "$base\results", "$base\images" | Out-Null
$log = "$base\logs\A_run_log.txt"
function Write-Log($m) { $s = "{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m; Add-Content -Path $log -Value $s -Encoding UTF8; $s }

if (-not (Test-Path $geo)) { Write-Log "geometry missing: $geo (make it with Experiment_09 wb_geometry_exp09.wbjn)"; exit 1 }
$env:EXP10A_RUN = $Run; $env:EXP10A_CASES = $Cases; $env:EXP10A_IMAGES = $Images
$env:EXP10A_SPHERE_R = $SphereR; $env:EXP10A_METHOD = $Method
$env:EXP10A_BIAS = $Bias; $env:EXP10A_MESHONLY = $MeshOnly
Write-Log "$Run static ($Cases), sphere r $SphereR mm, method $Method, axial bias '$Bias', mesh only $MeshOnly ..."
$sw = [Diagnostics.Stopwatch]::StartNew()
Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$base\scripts\A_wb_static.wbjn`"" -Wait
Write-Log ("$Run finished in {0:N1} min" -f $sw.Elapsed.TotalMinutes)
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(ANSYS261|AnsysWBU|SpaceClaim)$' } |
    ForEach-Object { Write-Log "  leftover process $($_.Name) $($_.Id) stopped"; Stop-Process -Id $_.Id -Force }
