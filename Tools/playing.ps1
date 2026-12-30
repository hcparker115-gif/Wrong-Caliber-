# Prints 1 while somebody is really playing: a copy of the game without -wcquit is open, and the mouse or keyboard was touched in the last five minutes. Otherwise 0.
$n = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'WrongCaliber-Win64*' -and $_.CommandLine -notlike '*wcquit*' }).Count
if ($n -eq 0) { 0; exit }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Idle { [StructLayout(LayoutKind.Sequential)] struct L { public uint s; public uint t; } [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref L l);
public static uint Sec() { L l = new L(); l.s = 8; return GetLastInputInfo(ref l) ? (unchecked((uint)Environment.TickCount - l.t)) / 1000 : 0; } }
'@
if ([Idle]::Sec() -lt 300) { 1 } else { 0 }
