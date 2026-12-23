<#
.SYNOPSIS
  Goes through all menus by itself, checks what they do, and takes a picture of every page. Never touches your saved game.
.EXAMPLE
  .\Test-Menus.ps1                        # everything, about two minutes
  .\Test-Menus.ps1 -Tests tour -Size 1280x720
  .\Test-Menus.ps1 -Tests save,load,damaged    # saving, a second start, and a broken file
#>
param([string[]]$Tests = @('tour', 'hurry', 'pad', 'save', 'load', 'damaged'), [string]$Size = '1920x1080', [string]$Tag = 'menu', [string]$Exe, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$w, $h = $Size -split 'x'
$dir = Join-Path $Game 'Saved\MenuTests\profile'
$bad = 0
foreach ($t in $Tests) {
  $a = @('-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', "-ResX=$w", "-ResY=$h", "-MenuTest=$t", "-MenuTag=$Tag-$t")
  # Only these three save, into a folder of their own.
  if ($t -in 'save', 'load', 'damaged') {
    if ($t -eq 'save' -and (Test-Path $dir)) { Remove-Item $dir -Recurse -Force }
    # Cut off in the middle, like after a power cut.
    if ($t -eq 'damaged') { $f = "$dir\Profile.json"; $text = Get-Content $f -Raw; Set-Content $f $text.Substring(0, [int]($text.Length / 2)) -NoNewline }
    $a += "-ProfileDir=$dir"
  }
  $log = Join-Path $Game "Saved\Logs\menus-$t.log"
  if (Test-Path $log) { Remove-Item $log }
  if ($Exe) { $job = Start-Tool $Exe ($a + "-abslog=$log") "menus-$t" }
  else { $job = Start-Tool "$(Find-Engine $Engine)\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" (@($Project, '-game') + $a + "-abslog=$log") "menus-$t" }
  if (-not $job.Process.WaitForExit(240000)) { $job.Process.Kill(); Write-Host "$t did not finish."; $bad++; continue }
  $lines = Get-Content $log | Select-String 'MENU:|Screens: no picture|Error: ' | ForEach-Object { $_.Line -replace '^\[.*?\]\[.*?\]', '' }
  Write-Host "== $t"; $lines | Where-Object { $_ -notmatch ' ok$' } | ForEach-Object { Write-Host $_ }
  if (-not ($lines -match 'ALL GOOD')) { $bad++ }
}
if ($bad) { throw "$bad of $($Tests.Count) menu tests failed." }
Write-Host "All menu tests passed. Pictures: $Game\Saved\MenuTests"
