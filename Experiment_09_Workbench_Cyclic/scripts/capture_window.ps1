# Experiment 09: capture the whole Mechanical window (tree + details + graphics) as a PNG.
# Used after wb_images_exp09.wbjn has left Mechanical open. Works even if the window is covered
# (PrintWindow with PW_RENDERFULLCONTENT). Output is scaled to 1600 px wide.
param([string]$Out = "$PSScriptRoot\..\images\wb_tree_screen.png")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class W {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
$p = Get-Process AnsysWBU -ErrorAction Stop | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
$h = $p.MainWindowHandle
[W]::ShowWindow($h, 3) | Out-Null          # maximize
Start-Sleep -Seconds 4
$r = New-Object W+RECT
[W]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.R - $r.L; $hh = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc(); [W]::PrintWindow($h, $dc, 2) | Out-Null; $g.ReleaseHdc($dc); $g.Dispose()
$nh = [int]($hh * 1600 / $w)
$out2 = New-Object System.Drawing.Bitmap 1600, $nh
$g2 = [System.Drawing.Graphics]::FromImage($out2)
$g2.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g2.DrawImage($bmp, 0, 0, 1600, $nh); $g2.Dispose()
$out2.Save([System.IO.Path]::GetFullPath($Out), [System.Drawing.Imaging.ImageFormat]::Png)
"captured ${w}x${hh} -> 1600x$nh : $Out"
