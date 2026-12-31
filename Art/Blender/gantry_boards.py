"""Arrange the unaltered Blender frames in review sheets with Windows GDI+."""
import os,subprocess,sys
from pathlib import Path
folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'Concepts'/'Drone'
cmd=r"""$ErrorActionPreference='Stop'
$Folder=$env:GANTRY_PROOFS
# Lay out unaltered proof frames at their native aspect ratios.
Add-Type -AssemblyName System.Drawing
$Folder = (Resolve-Path $Folder).Path
function New-GantryBoard([string]$Name,[string[]]$Frames,[string[]]$Labels,[int]$W,[int]$H){
    $cols=if($Frames.Length -eq 3){3}else{2}
    $rows=[int]($Frames.Length/$cols)
    $pad=24
    $bar=82
    $b=[Drawing.Bitmap]::new($cols*$W+($cols+1)*$pad,($H+$bar+$pad)*$rows+$pad)
    $g=[Drawing.Graphics]::FromImage($b)
    $g.Clear([Drawing.Color]::FromArgb(31,37,37))
    $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $font=[Drawing.Font]::new('Segoe UI Semibold',34,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
    $number=[Drawing.Font]::new('Consolas',31,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
    $gold=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(221,168,80))
    $white=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(237,234,221))
    for($i=0;$i -lt $Frames.Length;$i++){
        $img=[Drawing.Image]::FromFile((Join-Path $Folder ($Frames[$i]+'.png')))
        $x=$pad+($W+$pad)*($i%$cols)
        $y=$pad+($H+$bar+$pad)*[Math]::Floor($i/$cols)
        $factor=[Math]::Min($W/$img.Width,$H/$img.Height)
        $vw=[int]($img.Width*$factor)
        $vh=[int]($img.Height*$factor)
        $g.DrawImage($img,[int]($x+($W-$vw)/2),[int]($y+($H-$vh)/2),$vw,$vh)
        $img.Dispose()
        $g.DrawString(('0'+($i+1)),$number,$gold,$x+12,$y+$H+25)
        $g.DrawString($Labels[$i],$font,$white,$x+83,$y+$H+17)
    }
    $b.Save((Join-Path $Folder ($Name+'.png')),[Drawing.Imaging.ImageFormat]::Png)
    foreach ($item in @($font,$number,$gold,$white,$g,$b)){$item.Dispose()}
}
New-GantryBoard 'built' @('landed','lift','range','watch') @('Gantry    /    Ammunition','Cargo grab    /    In flight','Survey head    /    In flight','Long range    /    Heavy lift and guards') 1500 960
New-GantryBoard 'built_vs_concept' @('v2_2','landed') @('Gantry    /    Selected concept','Gantry    /    Production meshes') 1500 990

New-GantryBoard 'fans' @('speed0','speed1','speed2') @('Start','Half speed','Full speed') 1040 880
"""
subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],check=True,env=dict(os.environ,GANTRY_PROOFS=str(folder)),creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS)
