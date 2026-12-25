<#
.SYNOPSIS
  Goes through all menus by itself, checks what they do, and takes a picture of every page. Never touches your saved game.
.EXAMPLE
  .\Test-Menus.ps1                        # two side by side with 6 GB free, otherwise one at a time
  .\Test-Menus.ps1 -Tests tour -Size 1280x720
  .\Test-Menus.ps1 -Tests real   # a whole round from the menu, played to the end. Takes minutes
  .\Test-Menus.ps1 -Tests film -Video D:\menus.mp4   # films the way from the title into a round, and back to the garage
  .\Test-Menus.ps1 -Tests save,load,damaged    # saving, a second start, and a broken file
#>
param([string[]]$Tests = @('tour', 'mouse', 'book', 'drivers', 'stars', 'races', 'tricks', 'lying', 'items', 'danger', 'anywhere', 'slopes', 'kept', 'continue', 'hurry', 'pad', 'save', 'load', 'damaged'), [string]$Size = '1920x1080', [string]$Tag = 'menu', [string]$Exe, [string]$Engine = $env:UE_ROOT, [switch]$OneByOne, [string]$Video, [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }))
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Tests = @($Tests | ForEach-Object { $_ -split ',' })
$w, $h = $Size -split 'x'
$dir = Join-Path $Game "Saved\MenuTests\profile-$Tag"
if (-not $Exe) { $Engine = Find-Engine $Engine }

function Start-Menu([string]$t) {
  $a = @('-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', "-ResX=$w", "-ResY=$h", "-MenuTest=$t", "-MenuTag=$Tag-$t")
  # Only these three save, into a folder of their own.
  if ($t -in 'save', 'load', 'damaged') {
    if ($t -eq 'save' -and (Test-Path $dir)) { Remove-Item $dir -Recurse -Force }
    # Cut off in the middle, like after a power cut.
    if ($t -eq 'damaged') { $f = "$dir\Profile.json"; $text = Get-Content $f -Raw; Set-Content $f $text.Substring(0, [int]($text.Length / 2)) -NoNewline }
    $a += "-ProfileDir=$dir"
  }
  # F3's question and its pause come from the play log's clock, and that only runs in a test that asks for it.
  if ($t -eq 'kept') { $a += '-PlayLog' }
  if ($t -eq 'real') { $a += '-benchmark', '-UseFixedTimeStep', '-FPS=30' }
  if ($t -eq 'film') { $a += '-benchmark', '-UseFixedTimeStep', '-FPS=60', "-MenuVideo=$Video", "-FFmpeg=$FFmpeg" }
  $log = Join-Path $Game "Saved\Logs\menus-$Tag-$t.log"
  if (Test-Path $log) { Remove-Item $log }
  $job = if ($Exe) { Start-Tool $Exe ($a + "-abslog=$log") "menus-$t" }
  else { Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" (@($Project, '-game') + $a + "-abslog=$log") "menus-$t" }
  [pscustomobject]@{ Test = $t; Process = $job.Process; Log = $log; Until = (Get-Date).AddMinutes($(if ($t -in 'film', 'real') { 20 } else { 4 })); Tries = 1 }
}

function Test-Result($Job) {
  if (-not $Job.Process.HasExited) { $Job.Process.Kill(); Write-Host "== $($Job.Test) did not finish." }
  $lines = @(if (Test-Path $Job.Log) { Get-Content $Job.Log | Select-String 'MENU:|Screens: no picture|Error: |Ensure condition' | ForEach-Object { $_.Line -replace '^\[.*?\]\[.*?\]', '' } })
  Write-Host "== $($Job.Test)"; $lines | Where-Object { $_ -notmatch ' ok$' } | ForEach-Object { Write-Host $_ }
  [bool]($lines -match 'ALL GOOD')
}

# Only the tour can run alongside the others. Each saving test reads what the last one wrote.
$others = @($Tests | Where-Object { $_ -ne 'tour' })
$parallel = $false
if (-not $OneByOne -and $others.Count -and $Tests -contains 'tour') {
  try {
    # FreePhysicalMemory is in KB. Check once, before starting either copy of the game.
    $parallel = (Get-CimInstance Win32_OperatingSystem -ErrorAction Stop).FreePhysicalMemory -ge (6GB / 1KB)
  } catch {
    Write-Warning 'Could not read free memory. Running one menu test at a time.'
  }
}
$lanes = @()
if ($parallel) {
  $lanes += , @($Tests | Where-Object { $_ -eq 'tour' })
  $lanes += , $others
} else {
  $lanes += , $Tests
}
$todo = @($lanes | Where-Object { $_ } | ForEach-Object { $q = [Collections.Queue]::new(); $_ | ForEach-Object { $q.Enqueue($_) }; [pscustomobject]@{ Queue = $q; Job = $null } })
$bad = @()
while ($todo | Where-Object { $_.Job -or $_.Queue.Count }) {
  foreach ($lane in $todo) {
    # Now and then Unreal itself hangs before the game starts, while something else compiles. That says nothing about the menus.
    if ($lane.Job -and $lane.Job.Tries -eq 1 -and -not $lane.Job.Process.HasExited -and (Get-Date) -gt $lane.Job.Until -and -not (Select-String -Path $lane.Job.Log -Pattern 'MENU:|LogInit: Display: Engine is initialized' -Quiet)) {
      Write-Host "== $($lane.Job.Test): Unreal never got to the game. Once more."
      $lane.Job.Process.Kill(); $lane.Job.Process.WaitForExit()
      $lane.Job = Start-Menu $lane.Job.Test; $lane.Job.Tries = 2
      continue
    }
    if ($lane.Job -and ($lane.Job.Process.HasExited -or (Get-Date) -gt $lane.Job.Until)) {
      if (-not (Test-Result $lane.Job)) { $bad += $lane.Job.Test }
      $lane.Job = $null
    }
    if (-not $lane.Job -and $lane.Queue.Count) { $lane.Job = Start-Menu $lane.Queue.Dequeue() }
  }
  Start-Sleep -Milliseconds 300
}
if ($bad) { throw "Failed: $($bad -join ', ')." }
Write-Host "All menu tests passed. Pictures: $Game\Saved\MenuTests"
