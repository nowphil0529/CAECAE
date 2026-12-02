# Experiment 09: join the two half-width Cyclic Region views (high side | low side) into
# images/wb_cyclic_region.png (1600 x 1000). Inputs come from mech_images_exp09.py.
$img = Join-Path $PSScriptRoot "..\images"
Add-Type -AssemblyName System.Drawing
$a = [System.Drawing.Image]::FromFile((Resolve-Path "$img\_cyc_high.png"))
$b = [System.Drawing.Image]::FromFile((Resolve-Path "$img\_cyc_low.png"))
$o = New-Object System.Drawing.Bitmap 1600, 1000
$g = [System.Drawing.Graphics]::FromImage($o)
$g.DrawImage($a, 0, 0, 800, 1000); $g.DrawImage($b, 800, 0, 800, 1000)
$pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::Gray), 2
$g.DrawLine($pen, 800, 0, 800, 1000); $g.Dispose()
$out = [System.IO.Path]::GetFullPath("$img\wb_cyclic_region.png")
$o.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$a.Dispose(); $b.Dispose(); $o.Dispose()
Remove-Item "$img\_cyc_high.png", "$img\_cyc_low.png"
"joined -> $out"
