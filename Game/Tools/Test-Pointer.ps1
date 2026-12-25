<#
.SYNOPSIS
  Plays through the menus with the real mouse of Windows, checks that its pointer is visible in every menu and gone while driving, and takes pictures of the window with the pointer in them.
  It moves YOUR mouse for about a minute, so only start it when nobody is using the computer. Never touches your saved game.
.EXAMPLE
  .\Test-Pointer.ps1
  .\Test-Pointer.ps1 -Exe D:\Games\WipeoutBuggy\WipeoutBuggy.exe
#>
param([string]$Exe, [string]$Engine = $env:UE_ROOT, [string]$Size = '1600x900')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Hand {
  [StructLayout(LayoutKind.Sequential)] public struct P { public int X, Y; }
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Right, B; }
  [StructLayout(LayoutKind.Sequential)] public struct C { public int Size, Flags; public IntPtr Shape; public P At; }
  [StructLayout(LayoutKind.Sequential)] public struct I { public bool Icon; public int X, Y; public IntPtr Mask, Color; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out P p);
  [DllImport("user32.dll")] public static extern void mouse_event(uint what, int x, int y, uint data, UIntPtr extra);
  [DllImport("user32.dll")] public static extern bool GetCursorInfo(ref C c);
  [DllImport("user32.dll")] public static extern bool GetIconInfo(IntPtr icon, out I info);
  [DllImport("user32.dll")] public static extern bool DrawIcon(IntPtr dc, int x, int y, IntPtr icon);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr w, out R r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr w, ref P p);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr w);
  [DllImport("gdi32.dll")] public static extern bool DeleteObject(IntPtr o);
}
'@
[void][Hand]::SetProcessDPIAware()
$w, $h = $Size -split 'x'
$out = Join-Path $Game 'Saved\MenuTests\pointer'; New-Item -ItemType Directory -Force $out | Out-Null; Get-ChildItem $out -Filter *.png | Remove-Item
$log = Join-Path $Game 'Saved\Logs\pointer.log'; if (Test-Path $log) { Remove-Item $log }
$a = @('-nosplash', '-nosound', '-windowed', "-ResX=$w", "-ResY=$h", '-MenuTest=pointer', '-MenuTag=pointer', '-FORCELOGFLUSH', "-abslog=`"$log`"")
$p = $null
$was = New-Object Hand+P
if (-not [Hand]::GetCursorPos([ref]$was)) { throw 'Could not save the pointer position.' }
$seen = 0; $bad = @(); $n = 0; $until = (Get-Date).AddMinutes(4); $window = [IntPtr]::Zero
function Read-Log { if (Test-Path $log) { $s = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite'); $t = (New-Object IO.StreamReader $s).ReadToEnd(); $s.Close(); $t -split "`r?`n" } }
try {
  if ($Exe) { $p = Start-Process $Exe -ArgumentList $a -PassThru } else { $Engine = Find-Engine $Engine; $p = Start-Process "$Engine\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList (@("`"$Project`"", '-game') + $a) -PassThru }
  while (-not $p.HasExited -and (Get-Date) -lt $until) {
    $lines = @(Read-Log | Where-Object { $_ -match 'POINTER: (look|click|gone) ([\d.]+) ([\d.]+)' })
    if ($lines.Count -le $seen) { Start-Sleep -Milliseconds 100; continue }
    $null = $lines[$seen] -match 'POINTER: (look|click|gone) ([\d.]+) ([\d.]+)'; $seen++
    $what = $Matches[1]; $fx = [double]::Parse($Matches[2], [Globalization.CultureInfo]::InvariantCulture); $fy = [double]::Parse($Matches[3], [Globalization.CultureInfo]::InvariantCulture)
    $game = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and ($_.Id -eq $p.Id -or $_.Path -like '*WipeoutBuggy*') } | Select-Object -First 1
    if (-not $game) { $bad += 'no window'; break }
    $window = $game.MainWindowHandle; [void][Hand]::SetForegroundWindow($window)
    $r = New-Object Hand+R; [void][Hand]::GetClientRect($window, [ref]$r); $o = New-Object Hand+P; [void][Hand]::ClientToScreen($window, [ref]$o)
    $x = $o.X + [int]($fx * $r.Right); $y = $o.Y + [int]($fy * $r.B)
    # A real hand never jumps: a few steps, so the game sees it coming.
    foreach ($k in 4..0) { [void][Hand]::SetCursorPos($x + $k * 6, $y + $k * 4); [Hand]::mouse_event(1, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40 }
    Start-Sleep -Milliseconds 350
    $c = New-Object Hand+C; $c.Size = [Runtime.InteropServices.Marshal]::SizeOf([type][Hand+C]); [void][Hand]::GetCursorInfo([ref]$c)
    $there = ($c.Flags -band 1) -and $c.Shape -ne [IntPtr]::Zero
    $b = New-Object Drawing.Bitmap $r.Right, $r.B; $g = [Drawing.Graphics]::FromImage($b); $g.CopyFromScreen($o.X, $o.Y, 0, 0, $b.Size)
    if ($there) { $i = New-Object Hand+I; [void][Hand]::GetIconInfo($c.Shape, [ref]$i); $dc = $g.GetHdc(); [void][Hand]::DrawIcon($dc, $c.At.X - $o.X - $i.X, $c.At.Y - $o.Y - $i.Y, $c.Shape); $g.ReleaseHdc($dc); foreach ($m in $i.Mask, $i.Color) { if ($m -ne [IntPtr]::Zero) { [void][Hand]::DeleteObject($m) } } }
    $n++; $b.Save((Join-Path $out ('{0:00}-{1}.png' -f $n, $what))); $g.Dispose(); $b.Dispose()
    $good = if ($what -eq 'gone') { -not $there } else { $there }
    Write-Host ("{0:00} {1,-5} pointer {2,-9} {3}" -f $n, $what, $(if ($there) { 'visible' } else { 'not there' }), $(if ($good) { 'ok' } else { 'WRONG' })); if (-not $good) { $bad += "$n $what" }
    if ($what -eq 'click') {
      try { [Hand]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 70 }
      finally { [Hand]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero) }
    }
  }
  if (-not $p.HasExited) { [void]$p.WaitForExit(20000) }
} finally {
  try {
    if ($p -and -not $p.HasExited) { $p.Kill(); $p.WaitForExit() }
  } finally {
    [void][Hand]::SetCursorPos($was.X, $was.Y)
  }
}
$lines = @(Read-Log | Where-Object { $_ -match 'MENU:' }); $lines | Where-Object { $_ -notmatch ' ok$' } | ForEach-Object { Write-Host ($_ -replace '^\[.*?\]\[.*?\]', '') }
if ($bad -or $n -lt 15 -or -not ($lines -match 'ALL GOOD')) { throw "The pointer isn't right: $($bad -join ', '). Pictures: $out" }
Write-Host "The pointer is there in every menu and gone while driving. Pictures: $out"
